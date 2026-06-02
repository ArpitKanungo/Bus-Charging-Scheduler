# My Design Notes & Thought Process

## How the Engine Works (and Why)
Instead of trying to write a massive, complicated math algorithm to calculate the perfect day upfront, I built the scheduler using an event-driven timeline. The code basically processes a queue of chronological events, like a bus arriving or a charger opening up. 

I chose this because it is way easier to write, read, and debug. Real-world bus routes get messy. If we need to add a new rule tomorrow—like a driver taking a 15-minute coffee break—we can just drop a "break" event into the timeline for that specific bus without having to rebuild the entire system.

## Keeping Things Flexible (JSON + Pydantic)
I wanted to make sure that if the route or distances change next week, nobody has to go digging through the Python code to update numbers. 

Everything about our world—the stations, the segment distances, the fleet info, and the scoring weights—lives completely inside the JSON scenario files. The Python code just acts as a blank canvas that paints whatever the JSON tells it to. I also threw in `Pydantic` to handle the data loading. It basically acts as a guard dog, catching any typos or missing fields in the JSON before the data hits the simulation math and causes weird, silent bugs.

## Planning for "What Ifs"
While setting up the data structure, I tried to predict a few common requests the product team might throw at us later so the code wouldn't break:
1. **Adding more chargers:** The stations in the JSON have a `chargers` count (currently set to 1). If a station gets upgraded to 2 or 3 chargers down the line, we just update that number in the data file. The engine will only need a tiny tweak to handle a pool of chargers instead of a single slot.
2. **Different bus types:** Things like battery range and charge time are attached directly to each individual bus object in the JSON, not set as global constants. If the company buys a new fleet of fast-charging buses or uses older buses with degraded batteries, the system handles them natively.
3. **Changing the map:** Because the route is defined as a list of segments connecting points (A to B, B to C), adding a new station "E" just means adding a new segment to the JSON. The engine doesn't care how many stops there are; it just follows the chain.

## How to Add New Rules
I made sure to completely separate the "decision making" (`rules.py`) from the actual simulation loop (`engine.py`). 

If you ask me live to add a "Priority Pass" for specific buses, it’s a quick two-step fix that won't touch the core engine:
1. I'd add `has_priority: bool = False` to the bus model.
2. In `rules.py`, inside the `select_next_bus` loop, I'd check if that flag is True. If it is, I'd slice a massive chunk off its penalty score to automatically force it to the front of the line.