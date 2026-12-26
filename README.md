# Digital controller timing and simulation results

**SWYNEX VLSI Design Internship · Task 4**

[Simulation report (PDF)](SWYNEX-Task4-Report.pdf) · [Icarus run](https://github.com/vishnuvamsi396-gif/SWYNEX-Document-timing-and-results/actions/runs/51923355151) · [RTL output](icarus-task4.log) · [Validation table](validation-results.csv)

The controller produces a high output in just one of the 16 supplied cases. In T08, both inputs and enable are high while reset is low. T16 differs only in reset, which forces the output low even though the other three signals are high.

![Controller waveform and the effect of reset](SWYNEX-Waveform.png)

## Timing model

The previous [Task 3 design](https://github.com/vishnuvamsi396-gif/SWYNEX-Simulate-testbench/tree/cbeaa0bbd72d23af493b99300e5ac135cbb15ee5) is a combinational AND with active-high reset and enable. Its equation is `output_y = (~reset) & enable & input_a & input_b`. There is no stored state or clock. The data fields follow [the dictionary](data-dictionary.csv). R, E, A and B denote reset, enable, input_a and input_b in that order.

The bench drives one vector every 1 ns and samples after a `#1` wait, before the next vector is applied. Its simulator precision is 1 ps. T08 runs from 7 ns to just before 8 ns. The pulse width comes from the test stimulus. This zero-delay simulation does not measure propagation delay, clock frequency, setup or hold margins, or silicon performance.

## Reproduce

Run the commands in the repository root with Python 3 and Icarus Verilog (tested with version 12.0).

```sh
python3 verify.py
iverilog -g2012 -s tb -o sim controller.v tb.v
vvp sim
python3 verify.py --check-rtl
```

1. `verify.py` validates the supplied [practice-data.csv](practice-data.csv) and writes 16 binary rows, then three synthetic diagnostic rows to `vectors.mem`. Each row is REAB followed by the expected output.
2. [tb.v](tb.v) drives [controller.v](controller.v), compares four-state values with case inequality and saves `controller.vcd` and `rtl-results.txt`. An unexpected output fails the run.
3. The final Python step checks every RTL sample against the reference. The [workflow](.github/workflows/verify.yml) saves the results as [controller-results](https://github.com/vishnuvamsi396-gif/SWYNEX-Document-timing-and-results/actions/runs/51923355151/artifacts/17901808392). GitHub may require sign-in to download it. To inspect the actual simulator waveform locally, open `controller.vcd` in GTKWave.

## Evidence

| Case | Input REAB | Expected | RTL | Explanation |
| --- | --- | --- | --- | --- |
| T04 | 0011 | 0 | 0 | Enable blocks the output. |
| T07 | 0110 | 0 | 0 | Input B is low. |
| T08 | 0111 | 1 | 1 | All conditions for a high output hold. |
| T16 | 1111 | 0 | 0 | Reset overrides the enabled inputs. |
| S01 | 011X | X | X | An unknown B propagates. |
| S02 | 011Z | X | X | A high-impedance B yields an unknown AND result. |
| S03 | 111X | 0 | 0 | Reset masks an unknown input. |

All 19 intervals agreed with Icarus Verilog. The three S cases are synthetic. Two independent CSV checks, M01 and M02, rejected a blank field and an out-of-range value before simulation. The [validation table](validation-results.csv) lists the individual test cases and their evidence.

[trace.log](trace.log) and [reference.vcd](reference.vcd) describe the Python model. [icarus-task4.log](icarus-task4.log) contains the measured Task 4 job output. [task3-icarus.log](task3-icarus.log) is the earlier baseline. The graph uses the measured Task 4 samples with the bench's 1 ns schedule. It shows settled logic levels only.
