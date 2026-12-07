---
inclusion: always
---

# HuntFlow — Domain Context

## Application tracker

An application is a tracked opportunity. Use the same statuses in the UI, API, and tests: Saved, Applied, Interviewing, Offer, Rejected, and Withdrawn. Validate status changes in the service layer. Define and test the exact transition matrix in the tracker spec.

Reject duplicates for the same user, company, and role. Apply the same duplicate rule across entry points, including tracking a discovered posting. Decide normalization in the tracker spec.

Keep application deadlines, follow-up reminders, and stalled flags distinct. A stalled flag indicates no update for a user-configurable period. Define qualifying updates, timing, and defaults in the tracker spec. Group the dashboard by status.

## Discovery (optional Wave 2)

A posting comes from the approved job source. Match it deterministically against profile skills, locations, and seniority, with excluded companies filtered out before recommendations. Show a plain-language reason, such as “Matched three skills and a preferred location.” Record scoring weights and scale in the discovery spec. If alerts are implemented, notify only above the user's threshold and at most once per user and posting.

## Email suggestions (optional Wave 3)

Match recent messages to tracked applications using company name and sender domain. Rules classify interview invitations, rejections, offers, or unrelated messages. Create a suggestion only when there is a relevant match. The user confirms or dismisses the suggestion. Apply confirmed changes through existing status validation. Follow [the data retention rules](constraints.md).
