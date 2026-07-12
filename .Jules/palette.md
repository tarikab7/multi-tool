## 2024-06-23 - Add ARIA label to file browser close button
**Learning:** Found an icon-only modal close button ("×") without an `aria-label`, which makes it difficult for screen readers to understand.
**Action:** Added `aria-label="Close file browser"` to improve accessibility. Will look for similar icon-only buttons in modals across the application.
