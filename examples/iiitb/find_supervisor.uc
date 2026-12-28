# Milestone-level use case: reach Student Details, then Faculty Details.
# Expected effort 14 = traversal 6 + context-switch 8, two tied shortest walks.
usecase FindSupervisorDetails
start S1
T1: in S4            # Student Details (only entered from state 9)
T2: in S6 at 17      # Faculty Details
