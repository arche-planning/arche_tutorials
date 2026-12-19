# Register a custom C++ planner

Arche registers planners in C++ through `arche::PlannerRegistry` (`arche/planning/registry.hpp`).

## Implement `MotionPlanner`

Subclass `arche::MotionPlanner` (`arche/planning/planner.hpp`) and override `plan(...)`:

```cpp
#include "arche/planning/planner.hpp"
#include "arche/planning/registry.hpp"

class MyPlanner final : public arche::MotionPlanner {
public:
  explicit MyPlanner(const arche::Params& params) { /* read params */ }

  [[nodiscard]] arche::PlanResult plan(
      const arche::PlanningRequest& request,
      std::shared_ptr<const arche::SceneSnapshot> scene,
      std::stop_token stop = {}) const override {
    // Check stop.stop_requested() and request.time_budget.
    // Return a collision-free geometric Path in PlanResult.
  }
};
```

## Register the factory

Add a factory to `PlannerRegistry` with a unique ID:

```cpp
registry.add("custom/my_planner", [](const arche::Params& params) {
  return std::make_unique<MyPlanner>(params);
});
```

Duplicate or empty IDs throw `arche::Error(ErrorCode::InvalidGoal, ...)`. Unknown IDs passed to `registry.create(...)` throw `arche::Error(ErrorCode::Unsupported, ...)`.
