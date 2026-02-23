use actix_web::{App, HttpResponse, HttpServer, Responder, get, post, web};
use flate2::read::GzDecoder;
use serde::{Deserialize, Serialize};
use std::collections::VecDeque;
use std::io::{Read, Take};
use std::sync::Mutex;

#[derive(Serialize, Deserialize)]
struct Packet {
    date: String,
    text: String,
    secret: String,
}

struct StoredMessage {
    date: String,
    valid: bool,
}

struct AppState {
    messages: Mutex<VecDeque<StoredMessage>>,
    secret: String,
    flag: String,
}

#[get("/")]
async fn index(data: web::Data<AppState>) -> impl Responder {
    let messages = data.messages.lock().unwrap();

    let mut list = String::new();
    for (i, msg) in messages.iter().enumerate() {
        list.push_str(&format!(
            "<li>#{} — {} — подпись: {}</li>",
            i + 1,
            msg.date,
            if msg.valid { "OK" } else { "BAD" }
        ));
    }

    let html = format!(
        r#"
    <html>
      <head>
        <meta charset="utf-8">
        <title>Boba — получатель</title>
      </head>
      <body>
        <h1>Boba — получатель</h1>
        <p>blazing fast & memory safe 🦀✨</p>
        <h2>Полученные сообщения:</h2>
        <ul>
          {}
        </ul>
      </body>
    </html>
    "#,
        list
    );

    HttpResponse::Ok()
        .content_type("text/html; charset=utf-8")
        .body(html)
}

#[post("/submit")]
async fn submit(body: web::Bytes, data: web::Data<AppState>) -> impl Responder {
    if body.len() > 16 * 1024 {
        return HttpResponse::BadRequest().body("too big payload");
    }

    // Gzip decode with max_decompressed = 16 kb
    let decoder = GzDecoder::new(&body[..]);
    let mut limited_decoder: Take<GzDecoder<&[u8]>> = decoder.take(16 * 1024);
    let mut decompressed = Vec::new();

    if let Err(_) = limited_decoder.read_to_end(&mut decompressed) {
        return HttpResponse::BadRequest().body("decompress error or too big decompressed");
    }

    // Deserialize
    let packet: Packet = match bincode::deserialize(&decompressed) {
        Ok(p) => p,
        Err(_) => return HttpResponse::BadRequest().body("deserialize error"),
    };

    let valid = packet.secret == data.secret;

    // Save
    {
        let mut messages = data.messages.lock().unwrap();
        messages.push_back(StoredMessage {
            date: packet.date.clone(),
            valid,
        });
        if messages.len() > 100 {
            messages.pop_front();
        }
    }

    println!("Получено сообщение от {}", packet.date);

    if valid {
        HttpResponse::Ok().body(data.flag.clone())
    } else {
        HttpResponse::Unauthorized().body("wrong signature!!")
    }
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let secret = std::env::var("SECRET").unwrap_or_else(|_| "0123456789012345".into());
    println!("Стартует Boba({}) — получатель 🦀✨", secret);

    let state = web::Data::new(AppState {
        messages: Mutex::new(VecDeque::new()),
        secret,
        flag: std::env::var("FLAG")
            .unwrap_or_else(|_| "FLAG{blazing_fast_memory_safe_default_flag}".into()),
    });

    HttpServer::new(move || {
        App::new()
            .app_data(state.clone())
            .service(index)
            .service(submit)
    })
    .bind(("0.0.0.0", 8081))?
    .run()
    .await
}
