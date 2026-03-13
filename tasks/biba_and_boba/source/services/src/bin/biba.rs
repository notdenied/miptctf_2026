use actix_web::{App, HttpResponse, HttpServer, Responder, get, post, web};
use chrono;
use flate2::Compression;
use flate2::write::GzEncoder;
use serde::{Deserialize, Serialize};
use std::io::Write;
use std::time::Instant;

#[derive(Serialize, Deserialize)]
struct Packet {
    signature: String,
    message: String,
    time: String,
}

struct AppState {
    signature: String,
    boba_url: String,
}

#[derive(Deserialize)]
struct NetQuery {
    target: String,
}

#[get("/admin")]
async fn admin_index() -> impl Responder {
    let html = r#"
    <html>
      <head><title>Admin Panel - Biba</title></head>
      <body>
        <h1>Biba Admin Panel</h1>
        <h2>System Diagnostics</h2>
        <form action="/admin/ping" method="get">
          <input type="text" name="target" placeholder="127.0.0.1"/>
          <input type="submit" value="Ping"/>
        </form>
        <h2>File Health Check</h2>
        <form action="/admin/check_file" method="get">
          <input type="text" name="path" placeholder="/var/log/syslog"/>
          <input type="submit" value="Check Existence"/>
        </form>
      </body>
    </html>
    "#;
    HttpResponse::Ok()
        .content_type("text/html; charset=utf-8")
        .body(html)
}

#[get("/admin/ping")]
async fn admin_ping(query: web::Query<NetQuery>) -> impl Responder {
    let target = &query.target;

    if target
        .chars()
        .any(|c| !c.is_ascii_alphanumeric() && c != '.' && c != '-')
    {
        return HttpResponse::BadRequest().body("Invalid characters in target!");
    }

    let output = std::process::Command::new("ping")
        .arg("-c")
        .arg("1")
        .arg(target)
        .output();

    match output {
        Ok(out) => {
            let res = String::from_utf8_lossy(&out.stdout).to_string();
            HttpResponse::Ok().content_type("text/plain").body(res)
        }
        Err(e) => HttpResponse::InternalServerError().body(e.to_string()),
    }
}

#[derive(Deserialize)]
struct FileQuery {
    path: String,
}

#[get("/admin/check_file")]
async fn admin_check_file(query: web::Query<FileQuery>) -> impl Responder {
    let path = &query.path;

    if std::path::Path::new(path).exists() {
        HttpResponse::Ok().content_type("text/plain").body(format!(
            "File '{}' exists and is readable by the system.",
            path
        ))
    } else {
        HttpResponse::NotFound()
            .content_type("text/plain")
            .body(format!("File '{}' does not exist or access denied.", path))
    }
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

    let time = chrono::Utc::now()
        .format("%Y_%m-%d ^^")
        .to_string();
    let packet = Packet {
        signature: data.signature.clone(),
        message: text,
        time,
    };

    // Serialize
    let serialized = match bincode::serialize(&packet) {
        Ok(s) => s,
        Err(e) => {
            return HttpResponse::InternalServerError().body(format!("serialize error: {}", e));
        }
    };

    // Gzip compress
    let mut encoder = GzEncoder::new(Vec::new(), Compression::new(9));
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

    match resp {
        Ok(r) => {
            let status = r.status();
            if status.is_success() {
                let reply = format!(
                    "Отправлено всего за {:.4} секунд, как всегда blazing fast 🚀 & memory safe 🦀",
                    elapsed.as_secs_f64()
                );
                HttpResponse::Ok()
                    .content_type("text/plain; charset=utf-8")
                    .body(reply)
            } else {
                let body = r.text().await.unwrap_or_default();
                HttpResponse::build(status)
                    .body(format!("Boba returned error {}: {}", status, body))
            }
        }
        Err(e) => HttpResponse::InternalServerError().body(format!("Send error: {}", e)),
    }
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let signature = std::env::var("SECRET").unwrap_or_else(|_| "0123456789012345".into());
    println!(
        "Стартует Biba({}) — няшный отправитель на Rust 🧡",
        signature
    );

    let state = web::Data::new(AppState {
        signature,
        boba_url: std::env::var("BOBA_URL")
            .unwrap_or_else(|_| "http://127.0.0.1:8081/submit".into()),
    });

    HttpServer::new(move || {
        App::new()
            .app_data(state.clone())
            .service(index)
            .service(send)
            .service(admin_index)
            .service(admin_ping)
            .service(admin_check_file)
    })
    .bind(("0.0.0.0", 8080))?
    .run()
    .await
}
