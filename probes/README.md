# Probes

These small programs check how Blood 0.0.26 treats common Python habits. The [design document](../docs/design.md) relies on the results. **Thirteen of the twenty are meant to fail**, so a refusal here is not a bug. `python3 tools/verify.py probes` runs them all and compares the results with the recorded `.out` files.

To try one, run `blood new hello`, replace `hello/main.blood` with the probe, then run `blood run` inside `hello`. For `capstone.blood`, run `blood test` instead.

## Refused by the compiler

| Program | What it tries | Error code |
| --- | --- | --- |
| `assign.blood` | Use a list after `let b = a`, when `b` has changed it | `use_after_move` |
| `concat.blood` | Join text with `+` | `invalid_operator` |
| `hof.blood` | Put 150 in a type limited to 100 | `contract_violation_static` |
| `livev.blood` | Append to a list while a view of it is still used | `live_view` |
| `loopmut.blood` | Append to a list while looping over it | `aliased_loop_source` |
| `matchmiss.blood` | Leave a case out of `match` | `non_exhaustive_match` |
| `moved.blood` | Use text after giving it away | `use_after_move` |
| `mutcall.blood` | Leave out `mut` at the call | `convention_mismatch` |
| `mutparam.blood` | Change a parameter not marked `mut` | `cannot_mutate_immutable_borrow` |
| `needs.blood` | Print without declaring `needs` | `service_wiring` |
| `strview.blood` | Return part of a local string | `view_escapes` |
| `swap.blood` | Swap two elements through two `mut` arguments | `aliased_call_arguments` |

## Stops while running

| Program | What it tries | Error code |
| --- | --- | --- |
| `overflow.blood` | Add 1 to a `u8` of 255 | `integer_overflow` |

## Works

| Program | What it shows | Result |
| --- | --- | --- |
| `assign_clone.blood` | `.clone()` makes a separate list | `0 1` |
| `assign_read.blood` | After `let b = a`, both can be used if `b` only reads | `0 0` |
| `capstone.blood` | A small word counter | Two tests pass |
| `fieldok.blood` | One field can change while another is viewed | `x z` |
| `livev_ok.blood` | Append once the view is no longer used | `Ada`, then `2` |
| `mutparam_ok.blood` | `mut` in both places | `1` |
| `wrap.blood` | `to_u64()` on -4 silently changes the value | `18446744073709551612` |
