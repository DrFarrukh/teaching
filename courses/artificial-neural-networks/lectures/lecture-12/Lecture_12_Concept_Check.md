# SE-801 Lecture 12 — Concept Check (Student Copy)

**Time:** 15 minutes (in-class / self-check, no calculator)

1. **Vanilla RNN & BPTT:** In one or two sentences each: (a) What is the role of the hidden state $\mathbf{h}_t$ in a Vanilla RNN? (b) Why do gradients vanish across long sequences during Backpropagation Through Time (BPTT)?
2. **LSTM Gates & ResNet Parallel:** What do the forget gate $\mathbf{f}_t$ and input gate $\mathbf{i}_t$ control? Why does the additive update $\mathbf{c}_t = \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tilde{\mathbf{c}}_t$ solve vanishing gradients in a way similar to ResNet's $+\mathbf{x}$?
3. **Attention Hand Calculation:** Given $d_k = 4$, $\mathbf{q} = [1, 1, 0, 0]$, $\mathbf{k}_1 = [2, 2, 0, 0]$, $\mathbf{k}_2 = [0, 0, 2, 2]$, and $v_1 = 10, v_2 = 0$, compute the scaled scores, approximate softmax weights ($e^2 \approx 7.389$), and attended output.
4. **Transformers & Complexity:** Why do Transformers need Positional Encodings, and what is the $O(T^2)$ bottleneck of Self-Attention when $T$ becomes very large?
