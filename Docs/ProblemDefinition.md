# Event-driven Risk Score Calculation

## The Problem
Our current system recalculates risk scores in batch, causing delays for end users. We want to switch to a real-time, event-driven model.

## Task
Design and build a small service that reacts to changes in risk data and recalculates a total score automatically.

## Requirements
* Create two entities:
    - Risk: Contains fields like id, name, value (number), and category
    - RiskScore: A single aggregate value calculated as the sum of all Risk values grouped by category
* When a Risk is created or updated, trigger a recalculation of the affected category’s RiskScore
* Implement this using any event-driven architecture
* You may store data in memory or in a persistent store

## Considerations
* How would you ensure eventual consistency between updates and scores?
* What guarantees does your event model provide (e.g., is processing at-least-once or
exactly-once)?
* How would you structure your code to support additional event types?