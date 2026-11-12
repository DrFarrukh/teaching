"""Shared diagnostic charts for the Lecture 7 EDA notebook and slide export.

Every chart has a written question. The functions are deterministic and operate on the
deduplicated asset-day frame; no network access and no hidden state.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

INK, TEAL, AMBER, RUST, SLATE = '#12263A', '#1F8A7A', '#F2A541', '#C8553D', '#5B6B7A'
PAPER, MINT, LINE, WHITE = '#F4F7F9', '#DDF1EC', '#D5DDE3', '#FFFFFF'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11,
    'axes.edgecolor': LINE, 'axes.labelcolor': INK, 'text.color': INK,
    'xtick.color': SLATE, 'ytick.color': SLATE,
    'axes.spines.top': False, 'axes.spines.right': False,
    'figure.facecolor': WHITE, 'axes.facecolor': WHITE,
})

VIBRATION_BINS = [0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0]
VIBRATION_LABELS = ['0–2.5', '2.5–3', '3–3.5', '3.5–4', '4–4.5', '4.5–5', '5–6']


def wilson(k, n, z=1.96):
    """Wilson score interval for a proportion, returned in percentage points."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (centre - half), 100 * (centre + half)


def clean(ax, grid_axis='y'):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(labelsize=9.5)
    ax.grid(axis=grid_axis, color=LINE, lw=0.7, alpha=0.9)
    ax.set_axisbelow(True)


def panel(ax, title, sub=None, size=12.5):
    ax.text(0, 1.14 if sub else 1.04, title, transform=ax.transAxes, fontsize=size,
            fontweight='bold', color=INK, va='bottom')
    if sub:
        ax.text(0, 1.045, sub, transform=ax.transAxes, fontsize=9.0, color=SLATE, va='bottom')


def valid_features(frame):
    """Rows with an online sensor and in-range vibration and temperature."""
    return frame.loc[frame.sensor_online
                     & frame.vibration_mm_s.between(0, 12)
                     & frame.motor_temp_c.between(-20, 110)].copy()


def fig_distribution(frame):
    observed = frame.vibration_mm_s.dropna()
    costs = frame.repair_cost_usd.dropna()
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 3.7))
    bins = np.logspace(np.log10(1), np.log10(140), 58)
    axes[0].hist(observed, bins=bins, color=TEAL, edgecolor=WHITE, lw=.3)
    axes[0].set_xscale('log')
    axes[0].set_yscale('log')
    axes[0].axvline(12, color=RUST, ls='--', lw=1.2)
    axes[0].text(13, 700, 'limit 12\n14 sentinels at 99.9',
                 fontsize=9, color=RUST, va='top')
    axes[0].set_xlabel('observed vibration (mm/s, log scale)')
    axes[0].set_ylabel('asset-days (log scale)')
    panel(axes[0], 'Main mass and a sentinel spike', 'one impossible value is not a tail observation')
    clean(axes[0])

    axes[1].hist(costs, bins=np.logspace(np.log10(500), np.log10(32000), 24),
                 color=AMBER, edgecolor=WHITE, lw=.4)
    axes[1].set_xscale('log')
    axes[1].axvline(costs.median(), color=INK, lw=1.4)
    axes[1].text(costs.median() * 1.08, axes[1].get_ylim()[1] * .9,
                 f'median ${costs.median():,.0f}', fontsize=9, color=INK)
    axes[1].set_xlabel('repair cost (USD, log scale)')
    axes[1].set_ylabel('failures')
    panel(axes[1], 'Cost is right-skewed', f'n = {len(costs)} failures; the mean is above the median')
    clean(axes[1])
    fig.tight_layout()
    return fig


def fig_missingness(frame):
    groups = frame.groupby('sensor_online').failure_next_7d.agg(['count', 'sum', 'mean'])
    labels = ['telemetry online', 'telemetry offline']
    rate = [100 * groups.loc[True, 'mean'], 100 * groups.loc[False, 'mean']]
    ns = [int(groups.loc[True, 'count']), int(groups.loc[False, 'count'])]
    fig, ax = plt.subplots(figsize=(6.8, 3.5))
    bars = ax.bar(labels, rate, color=[TEAL, RUST], width=.5)
    for bar, value, n in zip(bars, rate, ns):
        ax.text(bar.get_x() + bar.get_width() / 2, value + .12, f'{value:.2f}%',
                ha='center', fontsize=14, fontweight='bold', color=INK)
        ax.text(bar.get_x() + bar.get_width() / 2, .18, f'n = {n:,}',
                ha='center', fontsize=9, color=WHITE if value > 2 else INK)
    ax.set_ylim(0, 6.2)
    ax.set_ylabel('failure in next 7 days (%)')
    panel(ax, 'Missing telemetry is not missing at random',
          'offline rows have a higher future failure rate; dropping them would bias the audit')
    clean(ax)
    fig.tight_layout()
    return fig


def fig_correlation(frame):
    columns = ['pressure_kpa', 'flow_lps', 'vibration_mm_s', 'motor_temp_c',
               'alarms_7d', 'days_since_service', 'asset_age_years', 'failure_next_7d']
    labels = ['pressure', 'flow', 'vibration', 'temp', 'alarms', 'days since service',
              'asset age', 'failure 7d']
    corr = valid_features(frame)[columns].corr()
    vib_target = corr.loc['vibration_mm_s', 'failure_next_7d']
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    image = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set_xticks(range(len(labels)), labels, rotation=38, ha='right')
    ax.set_yticks(range(len(labels)), labels)
    for i in range(len(labels)):
        for j in range(len(labels)):
            value = corr.iloc[i, j]
            ax.text(j, i, f'{value:.2f}', ha='center', va='center', fontsize=8.5,
                    color=WHITE if abs(value) > .52 else INK)
    panel(ax, 'Pooled correlation is a first look, not a finding',
          f'age–pressure {corr.loc["asset_age_years", "pressure_kpa"]:.2f}; '
          f'vibration–failure {vib_target:.2f} despite a visible risk threshold')
    fig.colorbar(image, ax=ax, shrink=.76, pad=.03, label='Pearson correlation')
    fig.tight_layout()
    return fig


def vibration_summary(frame):
    valid = valid_features(frame)
    valid['bin'] = pd.cut(valid.vibration_mm_s, VIBRATION_BINS, right=False, labels=VIBRATION_LABELS)
    summary = valid.groupby('bin', observed=False).failure_next_7d.agg(['count', 'sum', 'mean'])
    summary['rate'] = 100 * summary['mean']
    summary[['lo', 'hi']] = [wilson(int(k), int(n)) for k, n in zip(summary['sum'], summary['count'])]
    return summary.reset_index()


def fig_vibration(frame):
    summary = vibration_summary(frame)
    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    x = np.arange(len(summary))
    ax.bar(x, summary.rate, color=[TEAL if i < 3 else AMBER for i in range(len(summary))],
           width=.64)
    ax.errorbar(x, summary.rate, yerr=[summary.rate - summary.lo, summary.hi - summary.rate],
                fmt='none', ecolor=INK, capsize=4, lw=1.2)
    for xi, row in zip(x, summary.itertuples()):
        label_y = min(max(row.rate, min(row.hi, 11.4)) + .35, 11.9)
        ax.text(xi, label_y, f'{row.rate:.1f}%', ha='center',
                fontsize=10.5, fontweight='bold', color=INK)
        ax.text(xi, .16, f'n={row.count:,}', ha='center', fontsize=8, color=WHITE)
    ax.axvline(2.5, color=RUST, ls='--', lw=1.3)
    ax.text(2.6, 10.4, 'candidate threshold 3.5', color=RUST, fontsize=9.5)
    ax.set_xticks(x, [label.replace('–', '–\n') for label in summary['bin'].astype(str)])
    ax.set_ylim(0, 12.6)
    ax.set_ylabel('failure in next 7 days (%)')
    panel(ax, 'Risk rises after a threshold, not in a straight line',
          'valid online rows only; bars are Wilson 95% intervals')
    clean(ax)
    fig.subplots_adjust(left=.09, right=.98, bottom=.23, top=.80)
    return fig


def asset_pressure_summary(frame):
    asset = frame.groupby('asset_id').agg(
        pressure_kpa=('pressure_kpa', 'mean'),
        failure_rate=('failure_next_7d', 'mean'),
        asset_age_years=('asset_age_years', 'first'),
        readings=('failure_next_7d', 'size')).reset_index()
    asset['band'] = pd.qcut(asset.pressure_kpa, 3, labels=['low', 'mid', 'high'])
    summary = asset.groupby('band', observed=True).agg(
        assets=('asset_id', 'size'), mean_pressure=('pressure_kpa', 'mean'),
        mean_age=('asset_age_years', 'mean'), failure_rate=('failure_rate', 'mean')).reset_index()
    summary['failure_pct'] = 100 * summary.failure_rate
    return asset, summary


def confound_correlations(frame):
    pooled = frame[['pressure_kpa', 'failure_next_7d']].corr().iloc[0, 1]
    asset = frame.groupby('asset_id').agg(
        pressure=('pressure_kpa', 'mean'), failure=('failure_next_7d', 'mean'))
    between = asset.corr().iloc[0, 1]
    demeaned = frame[['asset_id', 'pressure_kpa', 'failure_next_7d']].copy()
    demeaned['pressure_within'] = demeaned.pressure_kpa - demeaned.groupby('asset_id').pressure_kpa.transform('mean')
    demeaned['failure_within'] = demeaned.failure_next_7d - demeaned.groupby('asset_id').failure_next_7d.transform('mean')
    within = demeaned[['pressure_within', 'failure_within']].corr().iloc[0, 1]
    return {'pooled': pooled, 'between_assets': between, 'within_assets': within}


def fig_pressure(frame):
    asset, summary = asset_pressure_summary(frame)
    corr = confound_correlations(frame)
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 3.9), gridspec_kw={'width_ratios': [1.1, 1]})
    x = np.arange(len(summary))
    axes[0].bar(x, summary.failure_pct, color=[TEAL, AMBER, RUST], width=.58)
    for xi, row in zip(x, summary.itertuples()):
        axes[0].text(xi, row.failure_pct + .18, f'{row.failure_pct:.1f}%', ha='center',
                     fontsize=12, fontweight='bold')
        axes[0].text(xi, .16, f'age {row.mean_age:.0f} yr', ha='center', fontsize=9, color=WHITE)
    axes[0].set_xticks(x, [f'{b}\n{int(p)} kPa' for b, p in zip(summary.band, summary.mean_pressure)])
    axes[0].set_ylim(0, 7.0)
    axes[0].set_ylabel('asset failure rate (%)')
    panel(axes[0], 'High-pressure assets fail more often',
          'but they are also much older; the pattern is between assets, not within one')
    clean(axes[0])

    scatter = axes[1].scatter(asset.pressure_kpa, 100 * asset.failure_rate,
                              c=asset.asset_age_years, cmap='YlOrRd', s=52,
                              edgecolor=WHITE, linewidth=.5)
    slope, intercept = np.polyfit(asset.pressure_kpa, 100 * asset.failure_rate, 1)
    xline = np.linspace(asset.pressure_kpa.min(), asset.pressure_kpa.max(), 20)
    axes[1].plot(xline, slope * xline + intercept, color=INK, lw=1.3, ls='--')
    axes[1].text(.04, .92, f'between assets: r = {corr["between_assets"]:+.2f}',
                 transform=axes[1].transAxes, fontsize=9.5, color=RUST, fontweight='bold')
    axes[1].set_xlabel('asset mean pressure (kPa)')
    axes[1].set_ylabel('asset failure rate (%)')
    panel(axes[1], 'Every point is one asset', 'colour is asset age; older assets sit up and to the right')
    clean(axes[1], 'both')
    fig.colorbar(scatter, ax=axes[1], shrink=.78, pad=.03, label='asset age (years)')
    fig.tight_layout()
    return fig


def site_summary(frame):
    summary = frame.groupby('site_id').failure_next_7d.agg(['count', 'sum', 'mean'])
    summary['rate'] = 100 * summary['mean']
    summary[['lo', 'hi']] = [wilson(int(k), int(n)) for k, n in zip(summary['sum'], summary['count'])]
    return summary.sort_values('rate', ascending=False).reset_index()


def fig_sites(frame):
    summary = site_summary(frame)
    fig, ax = plt.subplots(figsize=(8.8, 3.8))
    x = np.arange(len(summary))
    ax.bar(x, summary.rate, color=TEAL, width=.62, alpha=.9)
    ax.errorbar(x, summary.rate, yerr=[summary.rate - summary.lo, summary.hi - summary.rate],
                fmt='none', ecolor=INK, capsize=4, lw=1.2)
    for xi, row in zip(x, summary.itertuples()):
        ax.text(xi, row.hi + .16, f'{row.rate:.2f}%', ha='center', fontsize=10.5, fontweight='bold')
    ax.set_xticks(x, summary.site_id)
    ax.set_ylim(0, 8.5)
    ax.set_ylabel('failure in next 7 days (%)')
    panel(ax, 'Site differences are large and precisely estimated',
          '2,920 asset-days per site; bars are Wilson 95% intervals')
    clean(ax)
    fig.tight_layout()
    return fig


def small_n_summary(frame):
    asset = frame.groupby(['site_id', 'asset_id']).failure_next_7d.max().reset_index()
    summary = asset.groupby('site_id').failure_next_7d.agg(['count', 'sum', 'mean'])
    summary['rate'] = 100 * summary['mean']
    summary[['lo', 'hi']] = [wilson(int(k), int(n)) for k, n in zip(summary['sum'], summary['count'])]
    return summary.sort_values('rate', ascending=False).reset_index()


def fig_small_n(frame):
    summary = small_n_summary(frame)
    fig, ax = plt.subplots(figsize=(8.8, 3.7))
    x = np.arange(len(summary))
    ax.bar(x, summary.rate, color=AMBER, width=.6)
    ax.errorbar(x, summary.rate, yerr=[summary.rate - summary.lo, summary.hi - summary.rate],
                fmt='none', ecolor=INK, capsize=4, lw=1.2)
    for xi, row in zip(x, summary.itertuples()):
        ax.text(xi, row.hi + 3.0, f'{int(row.sum)}/{int(row.count)}', ha='center',
                fontsize=10.5, fontweight='bold')
    ax.set_xticks(x, summary.site_id)
    ax.set_ylim(0, 118)
    ax.set_ylabel('assets with ≥1 failure (%)')
    panel(ax, 'A percentage with n = 8 carries little certainty',
          'the asset-level ranking is coarse and the intervals overlap heavily')
    clean(ax)
    fig.tight_layout()
    return fig


def calibration_summary(frame):
    valid = valid_features(frame)
    valid['month'] = valid.observed_on.dt.to_period('M').dt.to_timestamp()
    return (valid.groupby(['month', 'calibration_group'])
            .vibration_mm_s.mean().unstack().reset_index())


def fig_calibration(frame):
    monthly = calibration_summary(frame)
    valid = valid_features(frame)
    valid['period'] = np.where(valid.observed_on < pd.Timestamp('2026-04-01'), 'before', 'after')
    groups = [('A', 'before'), ('A', 'after'), ('B', 'before'), ('B', 'after')]
    box_data = [valid.loc[(valid.calibration_group == g) & (valid.period == p), 'vibration_mm_s']
                for g, p in groups]

    fig, axes = plt.subplots(1, 2, figsize=(11.6, 3.8), gridspec_kw={'width_ratios': [1.35, 1]})
    ax = axes[0]
    ax.plot(monthly.month, monthly['A'], color=SLATE, marker='o', ms=4, lw=1.8, label='group A (no step)')
    ax.plot(monthly.month, monthly['B'], color=RUST, marker='o', ms=4, lw=2.0, label='group B (calibration step)')
    ax.axvline(pd.Timestamp('2026-04-01'), color=AMBER, ls='--', lw=1.5)
    ax.text(pd.Timestamp('2026-04-08'), 3.72, '+0.9 mm/s\non one date', fontsize=9, color=RUST)
    ax.set_ylabel('mean observed vibration (mm/s)')
    ax.set_ylim(2.4, 4.1)
    ax.legend(frameon=False, ncol=2, loc='lower left', fontsize=9)
    panel(ax, 'A fleet-wide step on one date is a sensor event',
          'half the sensors shift together while the control group stays flat')
    clean(ax)

    box = axes[1].boxplot(box_data, patch_artist=True, widths=.58,
                          medianprops={'color': INK, 'lw': 1.8},
                          flierprops={'marker': 'o', 'ms': 3, 'alpha': .5,
                                      'markerfacecolor': SLATE, 'markeredgecolor': SLATE})
    for patch, color in zip(box['boxes'], [MINT, MINT, '#F6D6C8', '#F6D6C8']):
        patch.set_facecolor(color)
        patch.set_edgecolor(SLATE)
    axes[1].set_xticks(range(1, 5), ['A\nbefore', 'A\nafter', 'B\nbefore', 'B\nafter'])
    axes[1].set_ylabel('observed vibration (mm/s)')
    panel(axes[1], 'The whole distribution moves', 'boxplots show median, spread and outliers')
    clean(axes[1])
    fig.tight_layout()
    return fig


def calibration_table(frame):
    valid = valid_features(frame).copy()
    valid['period'] = np.where(valid.observed_on < pd.Timestamp('2026-04-01'), 'before', 'after')
    table = (valid.groupby(['calibration_group', 'period'])
             .agg(asset_days=('failure_next_7d', 'size'),
                  mean_vibration=('vibration_mm_s', 'mean'),
                  failures=('failure_next_7d', 'sum'),
                  failure_rate=('failure_next_7d', 'mean')).reset_index())
    table['mean_vibration'] = table.mean_vibration.round(2)
    table['failure_rate'] = (100 * table.failure_rate).round(2)
    return table


def fig_leakage(frame):
    groups = frame.groupby(frame.next_failure_code.notna()).failure_next_7d.agg(['count', 'sum', 'mean'])
    labels = ['column absent', 'code present']
    rates = [100 * groups.loc[False, 'mean'], 100 * groups.loc[True, 'mean']]
    counts = [int(groups.loc[False, 'count']), int(groups.loc[True, 'count'])]
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    bars = ax.bar(labels, rates, color=[TEAL, RUST], width=.5)
    for bar, value, n in zip(bars, rates, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 4.5, f'{value:.0f}%',
                ha='center', fontsize=17, fontweight='bold')
        ax.text(bar.get_x() + bar.get_width() / 2, 9 if value > 50 else 14,
                f'{n:,} rows', ha='center', fontsize=9,
                color=WHITE if value > 50 else SLATE)
    ax.set_ylim(0, 118)
    ax.set_ylabel('failure in next 7 days (%)')
    panel(ax, 'A post-outcome column predicts perfectly',
          '602 rows with a future failure code; 0 failures in the other 16,918 rows')
    clean(ax)
    fig.tight_layout()
    return fig


def holdout_summary(frame):
    valid = valid_features(frame)
    valid['half'] = np.where(valid.site_id.isin(['S01', 'S02', 'S03']), 'discovery', 'holdout')
    valid['high'] = valid.vibration_mm_s >= 3.5
    table = valid.groupby(['half', 'high']).failure_next_7d.agg(['count', 'sum', 'mean']).reset_index()
    table['rate'] = 100 * table['mean']
    table[['lo', 'hi']] = [wilson(int(k), int(n)) for k, n in zip(table['sum'], table['count'])]
    return table


def fig_holdout(frame):
    table = holdout_summary(frame)
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    halves = ['discovery', 'holdout']
    x = np.arange(2)
    width = .32
    for k, high in enumerate([False, True]):
        values = [table.loc[(table.half == h) & (table.high == high), 'rate'].iloc[0] for h in halves]
        lows = [table.loc[(table.half == h) & (table.high == high), 'lo'].iloc[0] for h in halves]
        highs = [table.loc[(table.half == h) & (table.high == high), 'hi'].iloc[0] for h in halves]
        ax.bar(x + (k - .5) * width, values, width=width,
               color=TEAL if not high else RUST, label='vibration < 3.5' if not high else 'vibration ≥ 3.5')
        ax.errorbar(x + (k - .5) * width, values,
                    yerr=[np.array(values) - np.array(lows), np.array(highs) - np.array(values)],
                    fmt='none', ecolor=INK, capsize=3, lw=1.1)
        for xi, value, high in zip(x + (k - .5) * width, values, highs):
            ax.text(xi, max(value, high) + .32, f'{value:.1f}%', ha='center',
                    fontsize=10, fontweight='bold')
    ax.set_xticks(x, ['discovery sites\nS01–S03', 'holdout sites\nS04–S06'])
    ax.set_ylim(0, 7.7)
    ax.set_ylabel('failure in next 7 days (%)')
    ax.legend(frameon=False, ncol=2, loc='upper left', fontsize=9)
    panel(ax, 'The threshold replicates in held-out sites',
          'direction survives; the magnitude is not a constant')
    clean(ax)
    fig.tight_layout()
    return fig
