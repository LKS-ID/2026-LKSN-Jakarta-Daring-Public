const kez: u8 = 0x73;
#[allow(non_upper_case_globals)]
const enc: [u8; 30] = [0x3F, 0x38, 0x20, 0x08, 0x15, 0x1A, 0x42, 0x01, 0x46, 0x07, 0x2C, 0x00, 0x07, 0x40,0x03, 0x2C, 0x07, 0x1C, 0x2C, 0x01, 0x06, 0x20, 0x00, 0x46, 0x07, 0x2C, 0x16, 0x0B,0x16, 0x0E,
];

#[allow(non_snake_case)]
fn jkUhjnl(data: &[u8]) -> Vec<u8> {
    data.iter().map(|byte| byte ^ kez).collect()
}

fn main() {
    use std::io::{self, Write};

    print!("Enter flag: ");
    let _ = io::stdout().flush();

    let mut input = String::new();
    if io::stdin().read_line(&mut input).is_err() {
        println!("Input error.");
        return;
    }

    let guess = input
        .trim_end_matches(|ch| ch == '\r' || ch == '\n')
        .as_bytes();
    let flag = jkUhjnl(&enc);

    if guess == flag.as_slice() {
        println!("Correct.");
    } else {
        println!("Wrong.");
    }
}
