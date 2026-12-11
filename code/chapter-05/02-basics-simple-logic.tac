-- Simple Tactus procedure without agents for BDD testing
-- This example uses only state primitives, no LLM calls required

-- Procedure with input, output, and state defined inline
Procedure {
    input = {
        target_count = field.number{required = false, description = "Target counter value", default = 5},
    },
    output = {
        final_count = field.number{required = true, description = "Final counter value"},
        message = field.string{required = true, description = "Status message"},
    },
    state = {
        counter = field.number{description = "Working counter", default = 0},
        phase = field.string{description = "Progress marker", default = "not_started"},
        message = field.string{description = "Working message", default = ""}
    },
    function(input)
  state.phase = "start"

  local target = input.target_count or 5
  for i = 1, target do
    state.counter = i
  end

  state.phase = "middle"
  state.message = "halfway"

  state.phase = "end"
  state.message = "complete"

  return {
    final_count = state.counter,
    message = state.message
  }
end
}

-- BDD Specifications
Specifications([[
Feature: Simple State Management
  Test basic state functionality without agents

  Scenario: State updates correctly
    Given the procedure has started
    When the procedure runs
    Then the state counter should be 5
    And the state message should be complete
    And the state phase should be end
    And the procedure should complete successfully

  Scenario: Outputs are returned
    Given the procedure has started
    When the procedure runs
    Then the output final_count should be 5
    And the output message should be complete

  Scenario: Iterations are tracked
    Given the procedure has started
    When the procedure runs
    Then the total iterations should be less than 10
]])
