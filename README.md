# Etiquette for working collaboratively

ADS is a pain in the ass to work on collaboratively, so we need some ground rules
so we dont bump into/mess up each others work.

- projects are organized as a hierarchy of
  - Workspace
    - library
      - Cell
        - Schematic (cell view)
        - symbol (cell view)

The project is organized so each block is its own cell, with its own schematic and symbol
(symbol is needed so we can 'use' each others designs by importing + wiring it up)

Also, for reasons I wont get into, ADS is **super** finicky about people editing each others files.

### DO NOT WORK ON A CELL VIEW UNLESS EVERYONE ELSE KNOWS YOU'RE WORKING ON IT

We can collaborate, but need to treat cell views like library books:

**if someone 'checks out' a cell, no one else can work on it until they've 'checked it' back in (i.e, pushed their commits)**
