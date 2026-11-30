# Task #61 — Final Regression Testing and Defect Resolution

**Project:** NestLink Student Accommodation  
**Date:** 30 November 2026  
**Working branch:** `feature/task-61-final-regression-testing`  
**Test environment:** Local Windows development environment, Python/pytest, FastAPI application  
**Status:** Automated regression passed; two UAT observations corrected and locally browser-verified; pull request pending

## Purpose and scope

Run the automated regression suite after UAT, investigate the two low-severity observations from Task #59, correct confirmed defects, and verify that existing student, landlord, and administrator functionality remains intact.

## Automated regression results

| Stage | Command | Result | Duration |
| --- | --- | --- | --- |
| Baseline before defect corrections | `python -m pytest tests -q` | 888 passed | 19.62 s |
| Targeted landlord lifecycle checks after OBS-01 code change | `python -m pytest tests/test_landlord_lifecycle.py -q` | 15 passed | 1.68 s |
| Targeted administrator/accessibility checks after updating expectations | `python -m pytest tests/test_admin_browser_workflows.py tests/test_accessible_workflows.py -q` | 42 passed | 2.35 s |
| Final full regression after corrections | `python -m pytest tests -q` | **888 passed, 0 failed** | **19.63 s** |

Earlier intermediate full-suite runs failed where tests still expected HTTP 401 for authenticated non-administrators; those expectations were reviewed and corrected to HTTP 403. One test for access *after logout* was retained as HTTP 401. The final complete suite passed.

## UAT observations and corrections

### OBS-01 — Incorrect back-button destination on pending listing edit page

**Observation:** The edit form always displayed “Back to Rejected Listings” and linked to the rejected listings page, including for pending listings.  
**Correction:** Updated `app/templates/landlord-edit.html` to conditionally select the button label and target according to `listing.status`: rejected listings return to Rejected Listings; other editable listings return to My Listings.  
**Verification:** Landlord lifecycle tests passed (15/15). Manual browser verification confirmed correct behaviour for the applicable listing states.  
**Disposition:** Corrected and locally verified.

### OBS-02 — Misleading session-expired message when access is forbidden

**Observation:** Authenticated students or landlords opening an administrator-only page received HTTP 401 and a sign-in/session-expired message instead of a permission-denied explanation.  
**Correction:** Changed the administrator role dependency in `app/dependencies/auth.py` to raise HTTP 403 for users who are signed in but lack the admin role. Added `app/templates/403.html` and a 403 exception handler in `app/main.py` for browser requests, retaining API JSON error handling. Preserved HTTP 401 for missing or invalid authentication. Updated affected test expectations accordingly.  
**Verification:** Targeted authorization tests passed (42/42). Full suite passed (888/888). Manual browser verification using a student account displayed “Access Denied” at `/admin/listings`.  
**Disposition:** Corrected and locally verified.

## Files involved in defect corrections

- `app/dependencies/auth.py`
- `app/main.py`
- `app/templates/landlord-edit.html`
- `app/templates/403.html` (new)
- `tests/test_accessible_workflows.py`
- `tests/test_admin_browser_workflows.py`
- `tests/test_admin_hold_policy.py`
- `tests/test_admin_provisional_force_deactivation.py`
- `tests/test_admin_review_controls.py`
- `tests/test_role_navigation.py`
- `tests/test_scenario.py`

## Conclusion and remaining action

The final local automated regression suite passed **888 of 888 tests with zero failures**. Both previously identified UAT usability observations have code corrections and local browser verification. No further failures were reported by the final automated run.

**Remaining release steps:** Review the changes, commit them to the Task #61 feature branch, open a pull request, and complete team review/merge. This report does not claim production deployment or an external sign-off.
