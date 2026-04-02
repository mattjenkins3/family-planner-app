# Methodology Notes

The app keeps its default assumptions in code so the browser UI can work locally without making new network requests after setup.

## Source approach

- Direct local defaults:
  - MIT Living Wage county tables for food, medical, childcare, housing, and adult launch support anchors.
  - Care.com local babysitter and night nanny rate pages.
  - Bankrate teen-driver state insurance averages.
  - College Board / CollegeTuitionCompare public tuition and room-board references.
- National benchmark defaults:
  - CollegeTuitionCompare private college and graduate tuition benchmarks.
  - EducationData medical school average cost.
  - CompareLawSchools annual law school averages.
  - ADA / Becker's recent dental tuition summary.
- Planning heuristics:
  - Clothing, toys, travel, orthodontics, premium hobbies, and some adult-support values are deliberately exposed as sliders because real household behavior varies too much for a single "right" number.

## Important modeling choices

- The per-child summary table includes the overlapping age bands the request asked for:
  - 16-18
  - 18-22
  - 22-30
- The family timeline can extend beyond 30 years when you model more than one child with birth spacing.
- The app supports both:
  - nominal future dollars
  - today's dollars
- Multi-child scenarios can assign selective categories, such as graduate or professional school, to only certain children.
- Multi-child scenarios can also reduce double counting in selected categories:
  - shared-service scaling for overlapping care and household help
  - reuse / hand-me-down scaling for later children in selected categories
- Education categories can use an extra inflation premium because tuition often rises faster than general inflation.
