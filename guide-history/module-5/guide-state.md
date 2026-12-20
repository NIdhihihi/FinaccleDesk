# Module 5 Guide State

**Current stage:** Finish
**Completed stages:** Start, Requirements, Execution Plan, Code Generation Plan, Code and Test Run

## Module
Fill in the four functions in `links.py`: signed Approve and Reject links, with HMAC-SHA256 signatures and "first click wins" logic.

## Summary
All four functions implemented and tested:
- `sign()`: HMAC-SHA256 signature generation
- `make_token()`: Token assembly with signature
- `check_token()`: Token validation with timing-safe comparison
- `record_decision()`: Atomic first-click-wins logic

All tests pass, code quality verified, ready to commit.
