# Family Planner Cost Projection App

This project is a locally hosted Streamlit app for modeling the cost of adding children to your family over a 30+ year horizon.

Hosted app: [family-planner.streamlit.app](https://family-planner.streamlit.app/)

## What the app does

- Lets you choose among six home locations:
  - Denver, Colorado
  - Summit County, Colorado
  - Chicago, Illinois
  - Austin, Texas
  - Minneapolis, Minnesota
  - Little Rock, Arkansas
- Lets you turn detailed cost categories on and off with checkboxes.
- Gives you slider-based controls for each selected category.
- Lets you assign selective categories like medical school, graduate school, cars, or launch support to specific children when modeling multiple kids.
- Uses overlap-aware multi-child logic so relevant categories can share services or reuse hand-me-downs instead of always stacking at 100% per child.
- Shows:
  - a long-range annual line chart
  - a lifetime category bar chart
  - per-child age-band summary numbers
  - annual household detail tables

## Run it locally

1. Open a terminal in this project directory:

   ```bash
   cd /Users/mattjenkins/Desktop/research/coding-projects/family-planner-app
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the Streamlit app:

   ```bash
   streamlit run app.py
   ```

5. Open the local URL Streamlit prints in the terminal.
   The default is usually [http://localhost:8501](http://localhost:8501).

## Notes on the defaults

- The app stores the cost assumptions in [projection_data.py](/Users/mattjenkins/Desktop/research/coding-projects/family-planner-app/projection_data.py) so it can run offline after setup.
- Location-sensitive defaults are based on stored local rate references and cost-of-living inputs gathered during development.
- Several lifestyle categories are intentionally modeled as editable planning heuristics rather than hard claims. The sliders are there so you can tune them to your household.

## Files

- Main app: [app.py](/Users/mattjenkins/Desktop/research/coding-projects/family-planner-app/app.py)
- Stored assumptions: [projection_data.py](/Users/mattjenkins/Desktop/research/coding-projects/family-planner-app/projection_data.py)
- Method notes: [docs/methodology.md](/Users/mattjenkins/Desktop/research/coding-projects/family-planner-app/docs/methodology.md)
