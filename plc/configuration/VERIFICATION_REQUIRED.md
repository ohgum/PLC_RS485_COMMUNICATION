# PLC deployment gate

No manufacturer-authenticated LX3V-0806MR manual or installed PLC project was
available. Do not compile or download guessed ladder instructions. Verify
model suffix, supply and terminal markings on the actual unit, UART port type,
master mode, official software and instruction syntax first. Proposed polling
sequence: initialize port; FC06 write command PDU 1..5; FC03 read 0..7;
validate slave/function/CRC, retry with bounded timeout; declare link loss
and issue machine-level safe shutdown. These are requirements, not ladder code.
