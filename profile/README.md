# refactor-op

Small Unity packages for gameplay systems, asynchronous work and UI.

## Gameplay

- [gas](https://github.com/refactor-op/com.refactor.gas) compiles attribute formulas to bytecode and recalculates cached values when their inputs change. The evaluator also runs outside Unity.
- [dynamics](https://github.com/refactor-op/com.refactor.dynamics) implements second-order dynamics for scalar values.

## Runtime

- [pooling](https://github.com/refactor-op/com.refactor.pooling) reuses objects and collections with scoped rentals. Capacity limits how many idle objects the pool retains.
- [busy-period](https://github.com/refactor-op/com.refactor.busy-period) queues UniTask operations so a batch shares one activation and shutdown cycle.

## Unity UI

- [ugui.views](https://github.com/refactor-op/com.refactor.ugui.views) shares prefab loads across concurrent requests while letting each caller cancel independently.
- [ugui.bounder](https://github.com/refactor-op/com.refactor.ugui.bounder) fits a RectTransform to its contents after layout.
- [ugui.mirror-padding](https://github.com/refactor-op/com.refactor.ugui.mirror-padding) mirrors the edges of a Simple Image into its padding.
