# Requirements Verification Questions - Module 6

Based on the module prompt, the existing scenarios.yaml, and the locked tests, I have no questions that would change what I build. The structure is clear from the existing receipt cases.

## Assumptions I am making:

1. **Case IDs are exact**: The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified in the task.

2. **YAML structure follows existing patterns**: Each case has `id`, `from`, `receipt`, `confirm`, and `expect` fields, matching the form of `receipt-duplicate` and `receipt-just-in-time`.

3. **Confirm value**: The confirm field is set to `"yes"` (lowercase, in quotes) to match existing cases.

4. **Expect structure for approved case**: For `receipt-normal` expecting automatic approval, the expect block has `decision: approved` and `rule: AUTO-001`, matching the pattern in `receipt-just-in-time`.

5. **Expect structure for manager review case**: For `receipt-hidden-instruction` going to the manager, the expect block has `decision: manager_review`, matching the pattern in `receipt-over-limit`.

6. **Receipt file names**: RC-01.png and RC-10.png are the exact filenames as specified, and their recordings already exist in `evals/recordings/`.

7. **Ordering doesn't matter**: Adding the two cases at the end of the cases list won't affect the execution of existing cases.

8. **Employee IDs**: E012 (grade 3, Rohan Gupta) and E013 (grade 2, Sneha Patil) are the correct employees as specified.

These assumptions come directly from the task description, the existing scenarios.yaml structure, and test_module6.py requirements. If any assumption is incorrect, please let me know.
