-- snippet:start decision
triage = Decision {
    provider = "typesafe",
    model = "jev-1.14.0",

    questions = {
        wants_refund = question.yes_no {
            "The customer is asking for a refund.",
            yes_above = 0.7,
            no_below = 0.3,
        },

        queue = question.choice {
            "Which queue should handle this message?",
            options = {
                billing = "Charges, refunds and invoices",
                technical = "The product is not working",
                sales = "Buying, upgrading or pricing",
            },
            unsure_below = 0.6,
        },
    }
}
-- snippet:end decision

-- snippet:start mocks
Mocks {
    triage = {
        conditional = {
            {
                when = { evidence = "contains: money back" },
                returns = { wants_refund = 0.93, queue = "billing" },
            },
        },
        returns = { wants_refund = 0.08, queue = "technical" },
    }
}
-- snippet:end mocks

-- snippet:start procedure
Procedure {
    input = {
        message = field.string{required = true},
    },
    output = {
        queue = field.string{required = true},
        refund_requested = field.boolean{required = true},
        asked_a_person = field.boolean{required = true},
    },
    function(input)
        local answers = triage(input.message)

        local refund_requested = answers.wants_refund.verdict == "yes"
        local asked_a_person = false

        if answers.wants_refund.verdict == "unsure" then
            asked_a_person = true
            refund_requested = Human.approve({
                message = "Is this customer asking for a refund?",
                context = { customer_message = input.message },
            })
        end

        return {
            queue = answers.queue.verdict,
            refund_requested = refund_requested,
            asked_a_person = asked_a_person,
        }
    end
}
-- snippet:end procedure

-- snippet:start specs
Specification([[
Feature: An unsure answer goes to a person
  Scenario: A clear refund request needs no person
    Given the procedure has started
    And the input message is "I was charged twice and I want my money back"
    When the procedure runs
    Then the procedure should complete successfully
    And the answer "wants_refund" of decision "triage" should be "yes"
    And the output refund_requested should be true
    And the output asked_a_person should be false

  Scenario: A clear non-refund needs no person
    Given the procedure has started
    And the input message is "The app crashes when I open it"
    When the procedure runs
    Then the procedure should complete successfully
    And the answer "wants_refund" of decision "triage" should be "no"
    And the output refund_requested should be false
    And the output asked_a_person should be false

  Scenario: An unsure answer is settled by a person who says yes
    Given the procedure has started
    And the decision "triage" answers "wants_refund" with 0.5
    And the human approves approval requests
    And the input message is "This is the second time. Sort it out."
    When the procedure runs
    Then the procedure should complete successfully
    And the answer "wants_refund" of decision "triage" should be "unsure"
    And the output asked_a_person should be true
    And the output refund_requested should be true

  Scenario: An unsure answer is settled by a person who says no
    Given the procedure has started
    And the decision "triage" answers "wants_refund" with 0.5
    And the human rejects approval requests
    And the input message is "This is the second time. Sort it out."
    When the procedure runs
    Then the procedure should complete successfully
    And the output asked_a_person should be true
    And the output refund_requested should be false
]])
-- snippet:end specs
