`timescale 1ns/1ps
module round_trip_test;
    reg clk = 0;
    reg enc_reset_n = 1;
    reg dec_reset_n = 1;
    reg [127:0] plaintext = 0, key = 0, expected_cipher = 0;
    wire [127:0] ciphertext, recovered, enc_state, dec_state;
    wire [3:0] enc_count, dec_count;
    wire enc_done, dec_done;
    wire [127:0] enc_round_key = enc_count <= 10 ? enc.rk[enc_count] : enc.rk[10];
    wire [127:0] dec_round_key = dec_count <= 10 ? dec.rk[10-dec_count] : dec.rk[0];
    integer vectors, status, passed = 0, step;
    reg [1023:0] vector_path;
    reg [127:0] enc_final_state, dec_final_state;

    aes128_encrypt enc(clk, enc_reset_n, plaintext, key, ciphertext, enc_done, enc_count, enc_state);
    aes128_decrypt dec(clk, dec_reset_n, ciphertext, key, recovered, dec_done, dec_count, dec_state);

    task tick;
        begin
            #5 clk = 1;
            #5 clk = 0;
        end
    endtask

    task reset_both;
        begin
            enc_reset_n = 0;
            dec_reset_n = 0;
            #1;
            if ({enc_count, dec_count, enc_done, dec_done, ciphertext, recovered,
                 enc_state, dec_state} !== 522'b0)
                $fatal(1, "Asynchronous reset did not clear outputs and state");
            tick;
        end
    endtask

    initial begin
        if (!$value$plusargs("vectors=%s", vector_path))
            $fatal(1, "Pass +vectors=<OpenSSL reference vector file>");
        vectors = $fopen(vector_path, "r");
        if (!vectors) $fatal(1, "Cannot open reference vectors");
        $dumpfile("round_trip.vcd");
        $dumpvars(0, round_trip_test);
        reset_both;
        status = $fscanf(vectors, "%h %h %h", plaintext, key, expected_cipher);
        while (status == 3) begin
            enc_reset_n = 1;
            if (passed == 0) begin
                #1;
                if (enc.rk[1] !== 128'hd6aa74fdd2af72fadaa678f1d6ab76fe ||
                    dec.rk[10] !== 128'h13111d7fe3944a17f307a78b4d2b30c5)
                    $fatal(1, "FIPS key schedule mismatch");
                tick;
                tick;
                reset_both;
                enc_reset_n = 1;
            end
            for (step = 1; step <= 11; step = step + 1) begin
                tick;
                if (enc_count !== step[3:0] || enc_done !== (step == 11))
                    $fatal(1, "Case %0d encryption control failed at edge %0d", passed + 1, step);
                if (step == 1 && enc_state !== (plaintext ^ key))
                    $fatal(1, "Initial AddRoundKey failed");
            end
            if (ciphertext !== expected_cipher)
                $fatal(1, "Case %0d expected %h, encryption gave %h", passed + 1, expected_cipher, ciphertext);
            enc_final_state = enc_state;
            dec_reset_n = 1;
            if (passed == 0) begin
                tick;
                tick;
                dec_reset_n = 0;
                #1;
                if ({dec_count, dec_done, dec_state, recovered} !== 261'b0)
                    $fatal(1, "Decryption reset during operation failed");
                dec_reset_n = 1;
            end
            for (step = 1; step <= 11; step = step + 1) begin
                tick;
                if (dec_count !== step[3:0] || dec_done !== (step == 11))
                    $fatal(1, "Case %0d decryption control failed at edge %0d", passed + 1, step);
                if ({enc_count, enc_done, enc_state, ciphertext} !==
                    {4'd11, 1'b1, enc_final_state, expected_cipher})
                    $fatal(1, "Encryption changed after done");
            end
            if (recovered !== plaintext)
                $fatal(1, "Case %0d expected %h, decryption gave %h", passed + 1, plaintext, recovered);
            dec_final_state = dec_state;
            repeat (3) begin
                tick;
                if ({dec_count, dec_done, dec_state, recovered} !==
                    {4'd11, 1'b1, dec_final_state, plaintext})
                    $fatal(1, "Decryption changed after done");
            end
            passed = passed + 1;
            $display("PASS %0d (11 edges each) input=%h key=%h expected_cipher=%h actual_cipher=%h expected_plain=%h actual_plain=%h",
                     passed, plaintext, key, expected_cipher, ciphertext, plaintext, recovered);
            reset_both;
            status = $fscanf(vectors, "%h %h %h", plaintext, key, expected_cipher);
        end
        if (!$feof(vectors) || passed != 26)
            $fatal(1, "Expected 26 complete reference vectors, got %0d", passed);
        $display("PASS: %0d round-trip cases, 0 failed", passed);
        $finish;
    end
endmodule
