// SPDX-License-Identifier: Apache-2.0
`timescale 1ns / 1ps

module uart_tb;
    localparam integer CLK_PERIOD = 10;
    localparam [15:0]  PRESCALE   = 16'd2;
    localparam integer BIT_CLKS   = 16; // PRESCALE * 8 = 2 * 8 = 16 clocks per bit

    reg         clk = 1'b0;
    reg         rst = 1'b1;
    reg  [7:0]  s_axis_tdata  = 8'd0;
    reg         s_axis_tvalid = 1'b0;
    wire        s_axis_tready;
    wire [7:0]  m_axis_tdata;
    wire        m_axis_tvalid;
    reg         m_axis_tready = 1'b0;
    reg         rxd_ext     = 1'b1;
    reg         loopback_en = 1'b0;
    wire        rxd_mux     = loopback_en ? txd : rxd_ext;
    wire        txd;
    wire        tx_busy;
    wire        rx_busy;
    wire        rx_overrun_error;
    wire        rx_frame_error;

    reg frame_err_seen   = 1'b0;
    reg overrun_err_seen = 1'b0;

    integer errors = 0;
    integer i, b, rx_count, mism;
    reg [7:0] test_tx_byte;
    reg [7:0] sent_mem [0:255];
    reg [7:0] recv_mem [0:255];

    always #(CLK_PERIOD / 2) clk = ~clk;

    // Latch single-cycle error pulses from uart_rx
    always @(posedge clk) begin
        if (rst) begin
            frame_err_seen   <= 1'b0;
            overrun_err_seen <= 1'b0;
        end else begin
            if (rx_frame_error)   frame_err_seen   <= 1'b1;
            if (rx_overrun_error) overrun_err_seen <= 1'b1;
        end
    end

    uart #(.DATA_WIDTH(8)) dut (
        .clk(clk),
        .rst(rst),
        .s_axis_tdata(s_axis_tdata),
        .s_axis_tvalid(s_axis_tvalid),
        .s_axis_tready(s_axis_tready),
        .m_axis_tdata(m_axis_tdata),
        .m_axis_tvalid(m_axis_tvalid),
        .m_axis_tready(m_axis_tready),
        .rxd(rxd_mux),
        .txd(txd),
        .tx_busy(tx_busy),
        .rx_busy(rx_busy),
        .rx_overrun_error(rx_overrun_error),
        .rx_frame_error(rx_frame_error),
        .prescale(PRESCALE)
    );

    task drive_rx_frame(input [7:0] data, input stop_bit);
        integer bit_idx;
        begin
            rxd_ext = 1'b0; // Start bit
            repeat (BIT_CLKS) @(posedge clk);
            for (bit_idx = 0; bit_idx < 8; bit_idx = bit_idx + 1) begin
                rxd_ext = data[bit_idx];
                repeat (BIT_CLKS) @(posedge clk);
            end
            rxd_ext = stop_bit; // Stop bit
            repeat (BIT_CLKS) @(posedge clk);
        end
    endtask

    initial begin
        // F1: Reset state
        rst = 1'b1;
        repeat (5) @(posedge clk);
        #1;
        if (txd !== 1'b1 || tx_busy !== 1'b0 || rx_busy !== 1'b0 || m_axis_tvalid !== 1'b0) begin
            $display("FAIL F1: Reset state mismatch");
            errors = errors + 1;
        end else begin
            $display("PASS F1: Reset state verified");
        end
        @(posedge clk);
        rst = 1'b0;
        repeat (5) @(posedge clk);

        // F2: Transmit one byte (0xA5, LSB first)
        test_tx_byte = 8'hA5;
        @(posedge clk);
        s_axis_tdata  <= test_tx_byte;
        s_axis_tvalid <= 1'b1;
        while (!s_axis_tready) @(posedge clk);
        @(posedge clk);
        s_axis_tvalid <= 1'b0;

        while (txd !== 1'b0) @(posedge clk);
        repeat (BIT_CLKS / 2) @(posedge clk);
        if (txd !== 1'b0) begin
            $display("FAIL F2: Start bit not 0");
            errors = errors + 1;
        end
        for (b = 0; b < 8; b = b + 1) begin
            repeat (BIT_CLKS) @(posedge clk);
            if (txd !== test_tx_byte[b]) begin
                $display("FAIL F2: Data bit %0d expected %b, got %b", b, test_tx_byte[b], txd);
                errors = errors + 1;
            end
        end
        repeat (BIT_CLKS) @(posedge clk);
        if (txd !== 1'b1) begin
            $display("FAIL F2: Stop bit not 1");
            errors = errors + 1;
        end
        while (tx_busy) @(posedge clk);
        $display("PASS F2: Single byte transmit verified");

        // F3: Receive one byte (0x3C)
        m_axis_tready = 1'b0;
        drive_rx_frame(8'h3C, 1'b1);
        while (!m_axis_tvalid) @(posedge clk);
        if (m_axis_tdata !== 8'h3C) begin
            $display("FAIL F3: Expected 0x3C, got 0x%02h", m_axis_tdata);
            errors = errors + 1;
        end else begin
            $display("PASS F3: Single byte receive verified (0x%02h)", m_axis_tdata);
        end
        @(posedge clk);
        m_axis_tready <= 1'b1;
        @(posedge clk);
        m_axis_tready <= 1'b0;
        repeat (5) @(posedge clk);

        // F4: Loopback 256 random bytes
        loopback_en        = 1'b1;
        m_axis_tready = 1'b1;
        rx_count           = 0;
        fork
            begin
                for (i = 0; i < 256; i = i + 1) begin
                    sent_mem[i] = $random & 8'hFF;
                    @(posedge clk);
                    s_axis_tdata  <= sent_mem[i];
                    s_axis_tvalid <= 1'b1;
                    @(posedge clk);
                    while (!s_axis_tready) @(posedge clk);
                    s_axis_tvalid <= 1'b0;
                    repeat (BIT_CLKS) @(posedge clk);
                end
            end
            begin
                while (rx_count < 256) begin
                    @(posedge clk);
                    if (m_axis_tvalid && m_axis_tready) begin
                        recv_mem[rx_count] = m_axis_tdata;
                        rx_count = rx_count + 1;
                    end
                end
            end
        join

        mism = 0;
        for (i = 0; i < 256; i = i + 1) begin
            if (sent_mem[i] !== recv_mem[i]) mism = mism + 1;
        end
        if (mism != 0) begin
            $display("FAIL F4: %0d mismatches in 256 loopback bytes", mism);
            errors = errors + 1;
        end else begin
            $display("PASS F4: 256 random loopback bytes matched with 0 mismatches");
        end
        loopback_en        = 1'b0;
        m_axis_tready = 1'b0;
        repeat (10) @(posedge clk);

        // F5: Framing error (stop bit = 0)
        frame_err_seen = 1'b0;
        drive_rx_frame(8'h55, 1'b0);
        repeat (4) @(posedge clk);
        if (frame_err_seen !== 1'b1) begin
            $display("FAIL F5: rx_frame_error did not assert");
            errors = errors + 1;
        end else begin
            $display("PASS F5: Framing error detected");
        end
        rxd_ext = 1'b1;
        repeat (10) @(posedge clk);

        // F6: Overrun error (second byte arrives while m_axis_tready == 0)
        overrun_err_seen   = 1'b0;
        m_axis_tready = 1'b0;
        drive_rx_frame(8'h11, 1'b1);
        while (!m_axis_tvalid) @(posedge clk);
        drive_rx_frame(8'h22, 1'b1);
        repeat (4) @(posedge clk);
        if (overrun_err_seen !== 1'b1) begin
            $display("FAIL F6: rx_overrun_error did not assert");
            errors = errors + 1;
        end else begin
            $display("PASS F6: Overrun error detected");
        end

        if (errors == 0)
            $display("ALL RTL REGRESSION TESTS (F1-F6) PASSED");
        else
            $display("RTL REGRESSION FAILED WITH %0d ERRORS", errors);
        $finish;
    end

    // Safety watchdog
    initial begin
        #10000000;
        $display("FAIL: Simulation watchdog timeout");
        $finish;
    end
endmodule
