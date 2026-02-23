use actix_web::{App, HttpResponse, HttpServer, Responder, get, post, web};
use chrono::Utc;
use flate2::Compression;
use flate2::write::GzEncoder;
use serde::{Deserialize, Serialize};
use std::io::Write;
use std::time::Instant;

#[derive(Serialize, Deserialize)]
struct Packet {
    date: String,
    text: String,
    secret: String,
}

struct AppState {
    secret: String,
    boba_url: String,
}

#[get("/")]
async fn index() -> impl Responder {
    let html = r#"
    <html>
      <head><title>Biba — отправитель</title></head>
      <body>
        <h1>Biba — отправитель</h1>
        <p>Я люблю Rust — blazing fast & memory safe! 🧡✨</p>
        <form action="/send" method="post">
          <textarea name="text" rows="6" cols="60" placeholder="Введи своё сообщение ~~"></textarea><br/>
          <input type="submit" value="Отправить"/>
        </form>
      </body>
    </html>
    "#;
    HttpResponse::Ok()
        .content_type("text/html; charset=utf-8")
        .body(html)
}

#[post("/send")]
async fn send(
    form: web::Form<std::collections::HashMap<String, String>>,
    data: web::Data<AppState>,
) -> impl Responder {
    let text = form.get("text").cloned().unwrap_or_default();
    let date = Utc::now().format("%Y-%m-%d %H;%M:%S ^^").to_string();

    let packet = Packet {
        date,
        text,
        secret: data.secret.clone(),
    };

    // Serialize (bincode)
    let serialized = match bincode::serialize(&packet) {
        Ok(s) => s,
        Err(e) => {
            return HttpResponse::InternalServerError().body(format!("serialize error: {}", e));
        }
    };

    // Gzip compress
    let mut encoder = GzEncoder::new(Vec::new(), Compression::default());
    if let Err(e) = encoder.write_all(&serialized) {
        return HttpResponse::InternalServerError().body(format!("gzip error: {}", e));
    }
    let compressed = match encoder.finish() {
        Ok(c) => c,
        Err(e) => {
            return HttpResponse::InternalServerError().body(format!("gzip finish error: {}", e));
        }
    };

    // Send
    let client = reqwest::Client::new();
    let start = Instant::now();
    let resp = client
        .post(&data.boba_url)
        .header("Content-Type", "application/octet-stream")
        .body(compressed.clone())
        .send()
        .await;

    let elapsed = start.elapsed();
    let bytes = compressed.len();

    match resp {
        Ok(r) => {
            println!(
                "Получен ответ: {:?}",
                r.bytes().await.unwrap_or("<error>".into())
            );
            let reply = format!(
                "Отправлено {} байт всего за {:.4} секунд, как всегда blazing fast 🚀 & memory safe 🦀",
                bytes,
                elapsed.as_secs_f64(),
            );
            HttpResponse::Ok()
                .content_type("text/plain; charset=utf-8")
                .body(reply)
        }
        Err(e) => HttpResponse::InternalServerError().body(format!("Send error: {}", e)),
    }
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let secret = std::env::var("SECRET").unwrap_or_else(|_| "0123456789012345".into());
    println!("Стартует Biba({}) — няшный отправитель на Rust 🧡", secret);

    let state = web::Data::new(AppState {
        secret,
        boba_url: std::env::var("BOBA_URL")
            .unwrap_or_else(|_| "http://127.0.0.1:8081/submit".into()),
    });

    HttpServer::new(move || {
        App::new()
            .app_data(state.clone())
            .service(index)
            .service(send)
    })
    .bind(("0.0.0.0", 8080))?
    .run()
    .await
}
