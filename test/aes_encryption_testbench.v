module encryption_test();

    reg clk;
    reg rst_n; // Active low reset
    reg [127:0] r_Key;
    reg [127:0] r_Plain_Text;

    wire [127:0] w_Cipher_Text;
    wire w_Done;
    wire [3:0] w_Round_Count;
    wire [127:0] w_State;

    // Instantiate Sequential AES
    aes128_encrypt AES(
        .clk(clk),
        .rst_n(rst_n),
        .plaintext(r_Plain_Text),
        .key(r_Key),
        .ciphertext(w_Cipher_Text),
        .done(w_Done),
        .round_count_out(w_Round_Count),
        .state_out(w_State)
    );

    // Clock generation (Period = 20ns, Freq = 50MHz)
    always #10 clk = ~clk;

    task check_result;
        input [31:0] test_number;
        input [127:0] expected;
        begin
            if (w_Done !== 1'b1 || w_Cipher_Text !== expected)
                $fatal(1, "Set %0d failed: expected %h, got %h (done=%b)",
                       test_number, expected, w_Cipher_Text, w_Done);
        end
    endtask

    initial begin
        $dumpfile("encryption_test.vcd");
        $dumpvars(0, encryption_test);

        // Initialize signals
        clk = 0;
        rst_n = 0; // Assert reset
        r_Key = 0;
        r_Plain_Text = 0;
        
        // Release reset
        #20 rst_n = 1;

        // ---------------------------------------------------------
        // Set 1: FIPS-197 example used by the browser
        // ---------------------------------------------------------
        // Pulse reset for new operation
        rst_n = 0; #20; rst_n = 1;
        
        r_Key        = 128'h000102030405060708090a0b0c0d0e0f;
        r_Plain_Text = 128'h00112233445566778899aabbccddeeff;
        
        // Wait for completion (11 cycles * 20ns = ~220ns -> use 500ns to be safe)
        #500; 
        $display("Set 1 Input  | Key: %h, Plain: %h", r_Key, r_Plain_Text);
        $display("Set 1 Output | Cipher: %h", w_Cipher_Text);
        check_result(1, 128'h69c4e0d86a7b0430d8cdb78070b4c55a);

        // ---------------------------------------------------------
        // Set 2: NIST SP 800-38A example
        // ---------------------------------------------------------
        rst_n = 0; #20; rst_n = 1;

        r_Key        = 128'h2b7e151628aed2a6abf7158809cf4f3c;
        r_Plain_Text = 128'h6bc1bee22e409f96e93d7e117393172a;
        #500;
        $display("Set 2 Input  | Key: %h, Plain: %h", r_Key, r_Plain_Text);
        $display("Set 2 Output | Cipher: %h", w_Cipher_Text);
        check_result(2, 128'h3ad77bb40d7a3660a89ecaf32466ef97);

        // ---------------------------------------------------------
        // Set 3: ASCII "Coding Is Fun!!!" / "Hello World!!!!!"
        // ---------------------------------------------------------
        rst_n = 0; #20; rst_n = 1;

        r_Key        = 128'h436f64696e672049732046756e212121; // "Coding Is Fun!!!"
        r_Plain_Text = 128'h48656c6c6f20576f726c642121212121; // "Hello World!!!!!"
        #500;
        $display("Set 3 Input  | Key: %h, Plain: %h", r_Key, r_Plain_Text);
        $display("Set 3 Output | Cipher: %h", w_Cipher_Text);
        check_result(3, 128'h45e85f234911a3197c16c18a1bc334b9);

        $display("PASS: all 3 encryption test cases");
        $finish;
    end
           
endmodule
