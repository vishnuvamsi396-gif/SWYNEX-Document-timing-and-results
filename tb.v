`timescale 1ns/1ps
module tb;
    reg reset, enable, input_a, input_b, expected;
    reg [4:0] vectors [0:18];
    wire output_y;
    integer i, fd;
    controller dut(reset, enable, input_a, input_b, output_y);
    initial begin
        $readmemb("vectors.mem", vectors);
        $dumpfile("controller.vcd");
        $dumpvars(0, reset, enable, input_a, input_b, expected, output_y);
        fd = $fopen("rtl-results.txt","w");
        if (!fd) $fatal(1, "Cannot open results file");
        for (i = 0; i < 19; i = i + 1) begin
            {reset, enable, input_a, input_b, expected} = vectors[i];
            #1;
            $display("Sample %0d ns  REAB=%b  expected=%b  observed=%b",
                     i+1, vectors[i][4:1], expected, output_y);
            $fdisplay(fd, "%0d %b %b %b", i+1, vectors[i][4:1], expected, output_y);
            if (output_y !== expected)
                $fatal(1, "Output mismatch in case %0d", i+1);
        end
        $fclose(fd);
        $display("PASS: 16 supplied cases and 3 synthetic checks");
        $finish;
    end
endmodule
