# Same use case as find_supervisor.uc, but Esc is forbidden.
# Expected result: UNREALIZABLE (Student Details can only be left with Esc).
usecase FindSupervisorNoEsc
start S1
never Esc
T1: in S4
T2: in S6 at 17
