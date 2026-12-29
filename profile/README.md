# refactor-op

We build small Unity packages that you can use independently.

When two screens request the same prefab, closing one shouldn't cancel the load for the other. [ugui.views](https://github.com/refactor-op/com.refactor.ugui.views) shares the load and gives each caller its own lifetime. Once a view is on screen, [ugui.bounder](https://github.com/refactor-op/com.refactor.ugui.bounder) can fit a RectTransform to its contents after layout. [ugui.mirror-padding](https://github.com/refactor-op/com.refactor.ugui.mirror-padding) fills the edges of a Simple Image with mirrored pixels.

[busy-period](https://github.com/refactor-op/com.refactor.busy-period) lets queued operations share one setup and teardown cycle. For objects you want to reuse across calls, [pooling](https://github.com/refactor-op/com.refactor.pooling) lets you borrow an instance for the duration of a scope and caps how many idle instances the pool keeps.

You can evaluate gameplay formulas without starting Unity. [gas](https://github.com/refactor-op/com.refactor.gas) compiles formulas to bytecode and caches results until their inputs change. For values that follow a moving target over time, [dynamics](https://github.com/refactor-op/com.refactor.dynamics) implements a second-order response for a single scalar.
