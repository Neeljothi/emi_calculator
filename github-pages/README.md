# EMI Studio - static edition

This is a standalone HTML/CSS/JavaScript conversion. No Python, Flask, database, build step, or server-side API is required.

## Deploy to GitHub Pages
1. Create a GitHub repository, e.g. `emi-studio`.
2. Upload **index.html**, **style.css**, and **script.js** to the repository root (not the enclosing folder).
3. In **Settings > Pages**, choose **Deploy from a branch**, branch **main**, folder **/(root)**, then Save.
4. Open the GitHub Pages URL shown in the Pages settings.

## Deploy to Render Static Site
- Service: **Static Site** (not Web Service).
- Connect the GitHub repository with the three files at its root.
- Build command: leave blank (or `echo Static site`).
- Publish directory: `.` (dot, meaning repository root).

## Run locally
Open `index.html` in a modern browser. All calculation logic works offline.

## Included features
- Home, car, personal, education, business and other loans with illustrative editable interest rates.
- Automatic EMI calculations, years + months, principal/interest doughnut chart.
- Year-wise repayment table, CSV download and sharing/copy summary, FAQs and loan descriptions.

## Limitations and assumptions
- The **admin dashboard is intentionally removed** because password authentication and durable administration cannot be secured with a static site alone. A separate hosted backend is needed for admin functions.
- Dates are interpreted by calendar month, assuming installments at monthly intervals; daily interest, lender-specific payment dates, moratoria, fees, floating rates and penalties are not modeled.
- All rates are illustrative, not current bank quotes.
- No input data is sent to a server by this code. Sharing is initiated by the user.
- Prepayment calculations and PDF reports have been removed as requested.
