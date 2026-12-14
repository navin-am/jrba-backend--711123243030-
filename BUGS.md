Task 4 – Bug Fix Report

Bug 1 – Due Date Calculation

Problem: The due date was calculated incorrectly.

Fix: Corrected the calculation to add 14 days to the borrowing date.

How I found it: I tested the due-date function with a known borrowing date and compared the result with the expected date.

Bug 2 – Late Days Calculation

Problem: The late-day calculation returned an incorrect result.

Fix: Corrected the calculation to count only days after the due date.

How I found it: I tested returns before, on and after the due date and checked the calculated late days.

Bug 3 – Fine Calculation

Problem: The fine calculation did not correctly apply the maximum fine limit.

Fix: Corrected the fine calculation to charge ₹2 per late day, with a maximum of ₹100.

How I found it: I tested a short delay and a delay exceeding the maximum fine limit.

Bug 4 – Borrowing Limit

Problem: The borrowing condition handled the maximum active-loan limit incorrectly.

Fix: Corrected the condition to allow a maximum of three active loans per member.

How I found it: I tested borrowing with two and three active loans.

Bug 5 – Overdue Detection

Problem: Overdue detection did not correctly compare dates.

Fix: Corrected the date comparison to identify unreturned loans past their due dates.

How I found it: I tested an overdue loan, a loan due today and a returned loan.

Bug 6 – Member Summary

Problem: The member summary did not correctly calculate loan and fine information.

Fix: Corrected the summary to calculate active loans, overdue loans and total fines.

How I found it: I tested the summary using loan records with different return statuses and fine values.
