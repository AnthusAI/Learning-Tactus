-- snippet:start decision
triage = Decision {
    provider = "typesafe",
    model = "jev-1.14.0",

    questions = {
        wants_refund = question.yes_no {
            "The customer is asking for a refund.",
        },
    }
}
-- snippet:end decision

-- snippet:start mocks
Mocks {
    triage = {
        returns = { wants_refund = 0.93 }
    }
}
-- snippet:end mocks

-- snippet:start procedure
Procedure {
    input = {
        message = field.string{required = true},
    },
    output = {
        refund_probability = field.number{required = true},
    },
    function(input)
        local answers = triage(input.message)

        return {
            refund_probability = answers.wants_refund.probability,
        }
    end
}
-- snippet:end procedure

-- snippet:start specs
Specification([[
Feature: A first decision
  Scenario: The answer is a probability
    Given the procedure has started
    And the input message is "I was charged twice and I want my money back"
    When the procedure runs
    Then the procedure should complete successfully
    And the output refund_probability should be 0.93
    And the decision "triage" should be asked exactly 1 time
]])
-- snippet:end specs
