# Task #59 — Final Deployed User Acceptance Testing (UAT)

## Project
COMP 3613 — NestLink Student Accommodation System

## Objective
Validate the production deployment against the 14 browser acceptance scenarios established in Task #50. Confirm that student, landlord, and administrator workflows function correctly on the deployed application; that listing lifecycle restrictions and role-based access are enforced; and that invalid form submissions do not create records.

## Test Environment

| Item | Value |
|---|---|
| Application | NestLink Student Accommodation System |
| Environment | Production deployment (Render, Python web service and PostgreSQL) |
| Deployment URL | https://student-accommodation-krip.onrender.com |
| GitHub repository | https://github.com/Gamer-Rats/student-accommodation |
| Branch | `main` |
| Deployed commit | `979e5efc06d28da533208038465a30300d82810b` |
| Relevant change | Pull request #46 — Homepage/navigation and listing layout update |
| Verification date | 28 November 2026 |
| Tester | Hailey |
| Browser | Google Chrome, desktop (including Incognito session for independent student login) |
| Accounts | `demo_student`, `demo_landlord`, `demo_admin` |
| Test data | Disposable demonstration listings and messages; no real property information |

**Evidence location:** `docs/uat/task-59/screenshots/`. All image references below are relative to this report and must be copied into that directory before committing the report. Do not include login passwords or session credentials in screenshots.

## Summary

| Measure | Result |
|---|---:|
| Acceptance scenarios executed | 14 |
| Passed | 14 |
| Failed | 0 |
| Blocked | 0 |
| Not run | 0 |
| Minor usability observations | 2 |

**Overall outcome: PASS for the 14 tested core acceptance scenarios**, with two minor interface issues documented below. This does not represent exhaustive penetration, concurrency, or cross-browser testing.

## Deployed UAT Scenarios

### UAT-01 — Student Authentication — PASS
**Steps:** Signed in using `demo_student` on the production login page and navigated to the student homepage.

**Expected:** Successful authentication, student-specific navigation, and no administrator navigation.

**Actual:** Sign-in succeeded and redirected to `/app/home`. The new homepage displayed Home, Browse listings, and Sign out; administrator controls were absent.

**Evidence:** [UAT-01.png](screenshots/UAT-01.png)

### UAT-02 — Student Browsing — PASS
**Steps:** Opened Browse Listings as the eligible student.

**Expected:** Active unrestricted listings displayed with essential details; inactive, pending, and rejected listings hidden.

**Actual:** Active Test Apartment (ID 1) appeared with St Augustine location, TT$2,500 rent, amenities and landlord contact details. Later lifecycle tests independently demonstrated that pending, approved-but-inactive, inactive, and rejected listings were hidden.

**Evidence:** [UAT-02.png](screenshots/UAT-02.png); cross-checks in UAT-06, UAT-08, UAT-09 and UAT-10.

### UAT-03 — Student Search Filters — PASS
**Steps:** Applied location, maximum rent, and amenity filters, then tested exclusions and an unsupported location value.

**Expected:** Exact matches returned; properties above maximum rent and partial amenity matches excluded; invalid area rejected.

**Actual:** St Augustine + TT$3,000 + `wifi` returned Test Apartment. Lowering the price to TT$2,000 returned no listings. Searching for partial amenity `wi` returned no listings. The request with `area=invalid_area` displayed the validation error “area must be St. Augustine or Mount Hope”.

**Evidence:** [UAT-03-01.png](screenshots/UAT-03-01.png), [UAT-03-02.png](screenshots/UAT-03-02.png), [UAT-03-03.png](screenshots/UAT-03-03.png), [UAT-03-04.png](screenshots/UAT-03-04.png)

### UAT-04 — Listing Details — PASS
**Steps:** Opened Test Apartment via View Details.

**Expected:** Correct title, location, rental price, amenities, contact details, and student messaging form.

**Actual:** Test Apartment (ID 1) displayed St Augustine, TT$2,500 monthly rent, Available status, wifi/parking/furnished, dummy landlord contact data, and the messaging form. The Photos area correctly stated that no photos had been provided; no photo URLs were supplied for this test property.

**Evidence:** [UAT-04.png](screenshots/UAT-04.png)

### UAT-05 — Student Messaging — PASS
**Steps:** Sent an inquiry as `demo_student`, then checked the landlord inbox as `demo_landlord`.

**Expected:** Successful submission and persisted message associated with the correct sender and listing.

**Actual:** The application displayed “Your message has been sent successfully to the landlord.” The landlord inbox contained the new inquiry from `demo_student`, associated with Test Apartment (ID 1); it was shown as message #2.

**Evidence:** [UAT-05.png](screenshots/UAT-05.png), [UAT-05-inbox.png](screenshots/UAT-05-inbox.png)

### UAT-06 — Landlord Listing Submission — PASS
**Steps:** Created Test Studio as `demo_landlord`, and checked the student browse page in a separate Incognito session.

**Expected:** New listing created with Pending status and hidden from students until approval and activation.

**Actual:** Test Studio (ID 2), Mount Hope, TT$2,200 initial rent was created with Pending status and submission success feedback. Student browsing displayed only active Test Apartment; Test Studio was hidden.

**Evidence:** [UAT-06.png](screenshots/UAT-06.png), [UAT-06-student-visibility.png](screenshots/UAT-06-student-visibility.png)

### UAT-07 — Landlord Listing Management — PASS
**Steps:** Edited Test Studio (ID 2) while Pending, changing its monthly rent from TT$2,200 to TT$2,300.

**Expected:** Permitted edits saved without incorrectly advancing lifecycle status.

**Actual:** The edit page showed a success notification; refreshed details showed rent TT$2,300 and status Pending. Other listing information remained intact. A misleading “Back to Rejected Listings” button appeared on the edit page (OBS-01).

**Evidence:** [UAT-07-01.png](screenshots/UAT-07-01.png), [UAT-07-02.png](screenshots/UAT-07-02.png)

### UAT-08 — Administrator Verification — PASS
**Steps:** As `demo_admin`, located Test Studio (ID 2) while Pending and selected Verify Listing. Then checked student visibility.

**Expected:** Status Pending → Approved; student browsing must not show the listing until landlord activation.

**Actual:** The updated TT$2,300 listing was visible in admin management. Verification succeeded, status became Approved, and the page showed “Awaiting landlord activation”. Student browsing still showed only active Test Apartment.

**Evidence:** [UAT-08-01.png](screenshots/UAT-08-01.png), [UAT-08-02.png](screenshots/UAT-08-02.png), [UAT-08-03.png](screenshots/UAT-08-03.png)

### UAT-09 — Administrator Rejection — PASS
**Steps:** Created Rejection House (ID 3) as a Pending listing. As admin, rejected it with a reason; as landlord, checked feedback; as student, checked visibility.

**Expected:** Status becomes Rejected, reason persists for owner, rejected listing hidden from students.

**Actual:** Rejection House, Mount Hope, TT$1,800 was rejected. The reason “Missing sufficient property information. Please provide additional accommodation details before resubmitting.” appeared in administrator management and the landlord's Rejected Listings page, which offered Edit and Resubmit. Student browsing did not show Rejection House.

**Evidence:** [UAT-09-01.png](screenshots/UAT-09-01.png), [UAT-09-02.png](screenshots/UAT-09-02.png), [UAT-09-03.png](screenshots/UAT-09-03.png), [UAT-09-04.png](screenshots/UAT-09-04.png)

### UAT-10 — Listing Activation and Deactivation — PASS
**Steps:** As landlord, activated Approved Test Studio (ID 2); as student, verified visibility; as landlord, deactivated it; as student, confirmed it disappeared.

**Expected:** Approved → Active makes listing visible; Active → Inactive removes it from student browsing.

**Actual:** Activation succeeded and student browsing showed two listings (Test Apartment and Test Studio). Deactivation succeeded with Inactive status and reactivation option; student browsing returned to one visible listing, Test Apartment.

**Evidence:** [UAT-10-01.png](screenshots/UAT-10-01.png), [UAT-10-02.png](screenshots/UAT-10-02.png), [UAT-10-03.png](screenshots/UAT-10-03.png), [UAT-10-04.png](screenshots/UAT-10-04.png)

### UAT-11 — Administrator Hold and Reverification — PASS
**Steps:** Reactivated Test Studio; admin force-deactivated it; landlord checked activation restriction; admin released hold and completed reverification; landlord reactivated.

**Expected:** Administrative force-deactivation creates Inactive status and hold; landlord cannot reactivate on hold; release requires reverification; reverification alone does not activate; owner may reactivate afterward.

**Actual:** Admin hold applied and landlord page displayed “Reactivation blocked by administrator”. After release, admin page displayed “Requires reverification” while status remained Inactive. Completing reverification removed that requirement but preserved Inactive. Landlord then successfully reactivated Test Studio to Active at TT$2,300.

**Evidence:** [UAT-11-01.png](screenshots/UAT-11-01.png), [UAT-11-02.png](screenshots/UAT-11-02.png), [UAT-11-03.png](screenshots/UAT-11-03.png), [UAT-11-04.png](screenshots/UAT-11-04.png), [UAT-11-05.png](screenshots/UAT-11-05.png), [UAT-11-06.png](screenshots/UAT-11-06.png)

### UAT-12 — Landlord Inbox — PASS
**Steps:** Returned to `demo_landlord` inbox after the listing lifecycle exercises.

**Expected:** Student inquiries persist and remain correctly associated with sender and owner listing.

**Actual:** Inbox displayed two messages. Message #2 from `demo_student` for Test Apartment (ID 1) remained available. **Scope note:** An additional second-landlord ownership isolation check was not rerun in this Task #59 browser session, and is not claimed as newly verified here.

**Evidence:** [UAT-12.png](screenshots/UAT-12.png)

### UAT-13 — Role-Based Access Restrictions — PASS
**Steps:** As `demo_student` and `demo_landlord`, attempted to navigate directly to `/admin/listings`.

**Expected:** Non-admin roles cannot access administrator listings or controls.

**Actual:** Both roles were denied access and shown the application's generic sign-in-required page rather than administrator listing controls. The wording “Your session expired or you need to sign in” is ambiguous when the real cause is insufficient role permissions (OBS-02).

**Evidence:** [UAT-13-01.png](screenshots/UAT-13-01.png), [UAT-13-02.png](screenshots/UAT-13-02.png)

### UAT-14 — Form Validation and Security — PASS
**Steps:** Attempted to submit a new landlord listing with required fields blank, with negative rent (`-500`), and with an invalid email (`invalid-email`). Exited the form and reviewed My Listings.

**Expected:** Invalid data is rejected; appropriate browser/application validation; no incorrect listing records created.

**Actual:** Empty required fields and negative rental price kept the user on the submission form for correction; the invalid email displayed the browser's missing-`@` validation message. Final My Listings inspection still showed exactly three valid test records: Test Apartment (ID 1, Active), Test Studio (ID 2, Active), and Rejection House (ID 3, Rejected); no invalid-price test listing was created. **Scope note:** The negative-price screenshot captures the invalid field and retained form, not a separate error banner; the final record count supports the absence of an erroneous listing.

**Evidence:** [UAT-14-01.png](screenshots/UAT-14-01.png), [UAT-14-02.png](screenshots/UAT-14-02.png), [UAT-14-03.png](screenshots/UAT-14-03.png), [UAT-14-04.png](screenshots/UAT-14-04.png)

## Defect / Observation Log

| ID | Related test | Severity | Description | Impact | Status |
|---|---|---|---|---|---|
| OBS-01 | UAT-07 | Low | Pending-listing edit page displays “Back to Rejected Listings” | Confusing navigation label; does not prevent saving changes | Open — minor usability correction recommended |
| OBS-02 | UAT-13 | Low | Unauthorized non-admin access displays “Your session expired or you need to sign in” instead of a role-specific access-denied explanation | Misleading explanation; admin page remains inaccessible | Open — minor copy/permission feedback improvement recommended |

No blocking defects were identified in the tested core workflows. The two observations above are not counted as scenario failures because the underlying acceptance criteria were met.

## Evidence Checklist

Before submission, confirm that **every screenshot referenced above is actually present** in `docs/uat/task-59/screenshots/`, is readable, and does not expose passwords or tokens. The images sent in the chat do not automatically appear in your local Git working tree. If a screenshot was not saved, capture it again or clearly note it as missing rather than claiming it exists.

## Conclusion

On 28 November 2026, the live NestLink deployment on Render was tested through 14 browser-based user acceptance scenarios, covering authentication, searching, listing details, messaging, landlord submission and editing, administrator approval and rejection, listing lifecycle transitions, administrator holds/reverification, access restrictions, and validation.

All 14 **core scenarios passed** based on observed responses and the associated screenshot evidence. Two low-severity interface observations remain documented for possible follow-up. The tested application is suitable for acceptance against these scenarios, subject to confirming screenshot files are present in the submitted repository.

## Task #60 — Final UAT Publication and Review Record

This section records the publication and review of the final deployed UAT evidence. It does not replace or repeat the test execution documented above.

| Item | Record |
|---|---|
| UAT execution date | 28 November 2026 |
| Tested release | `979e5efc06d28da533208038465a30300d82810b` |
| Test outcome | 14 passed, 0 failed, 0 blocked |
| Supporting evidence | 37 screenshots linked in this report |
| Outstanding observations | OBS-01 and OBS-02, both low severity and non-blocking |
| GitHub publication on `main` | **Confirmed** — [Task #59 PR #47](https://github.com/Gamer-Rats/student-accommodation/pull/47) merged on 28 November 2026; [published report](https://github.com/Gamer-Rats/student-accommodation/blob/main/docs/uat/task-59/uat-report.md) |
| Team review / acknowledgement | **Pending** |
| Reviewer and role | **Not yet recorded** |
| Review date | **Not yet recorded** |

**Proposed acceptance statement (for reviewer confirmation):**

> The final deployed UAT report and supporting evidence have been reviewed. All 14 defined core acceptance scenarios passed. The two documented low-severity usability observations do not block acceptance of these tested workflows. Acceptance is limited to the scenarios, environment, and testing scope stated in this report.

**Formal approval status:** Pending reviewer confirmation. Do not mark this statement as approved or signed until an authorized reviewer has actually confirmed it. A team acknowledgement may be documented in the associated pull request or Trello card if a handwritten signature is not required.
