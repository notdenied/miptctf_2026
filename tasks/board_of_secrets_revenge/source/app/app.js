const express = require("express");
const fileUpload = require("express-fileupload");
const path = require("path");
const sqlite3 = require("sqlite3").verbose();
const fs = require("fs");
const crypto = require("crypto");
const { spawn } = require("child_process");

const app = express();
const port = process.env.PORT || 3000;

const FLAG = process.env.FLAG || "MIPT{1234567}"; // MIPT{hex}
const ADMIN_COOKIE = process.env.ADMIN_COOKIE || "s3cr3t_4dm1n_c00k13";
const SECRET_KEY = process.env.SECRET_KEY || "super_secret_session_key_42";
const UPLOAD_DIR = path.join(__dirname, "uploads");

if (!fs.existsSync(UPLOAD_DIR)) {
    fs.mkdirSync(UPLOAD_DIR, { recursive: true });
}

const db = new sqlite3.Database(":memory:");
db.serialize(() => {
    db.run(`
    CREATE TABLE users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL
    )
  `);

    db.run(`
    CREATE TABLE tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      has_attachment BOOLEAN DEFAULT 0,
      attachment_id TEXT,
      attachment_name TEXT,
      FOREIGN KEY (user_id) REFERENCES users(id)
    )
  `);
});

function hashPassword(password) {
    return crypto.createHash("sha256").update(password).digest("hex");
}

function sanitizeFilename(name) {
    return name.toLowerCase().replace(/[^a-z.]/g, "");
}

function makeToken(userId) {
    return (
        crypto
            .createHmac("sha256", SECRET_KEY)
            .update(String(userId))
            .digest("hex") +
        "." +
        userId
    );
}

function parseToken(token) {
    if (!token) return null;
    const parts = token.split(".");
    if (parts.length !== 2) return null;
    const userId = parts[1];
    const expected =
        crypto
            .createHmac("sha256", SECRET_KEY)
            .update(String(userId))
            .digest("hex") +
        "." +
        userId;
    if (token !== expected) return null;
    return parseInt(userId, 10);
}

app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));
app.set("etag", "strong");
app.use(express.static(path.join(__dirname, "public")));
app.use(express.urlencoded({ extended: true }));
app.use(
    fileUpload({
        limits: { fileSize: 1024 * 1024 }, // 1MB
        abortOnLimit: true,
    }),
);

// Simple cookie parser
app.use((req, res, next) => {
    req.cookies = {};
    const cookieHeader = req.headers.cookie;
    if (cookieHeader) {
        cookieHeader.split(";").forEach((cookie) => {
            const parts = cookie.split("=");
            req.cookies[parts.shift().trim()] = decodeURIComponent(parts.join("="));
        });
    }
    next();
});

app.use((req, res, next) => {
    const userId = parseToken(req.cookies.token);
    const isAdmin = req.cookies.session === ADMIN_COOKIE;
    req.is_admin = isAdmin;
    res.locals.isAdmin = isAdmin;

    if (userId) {
        db.get("SELECT * FROM users WHERE id = ?", [userId], (err, row) => {
            if (err) console.error("[AUTH ERROR]", err);
            req.user = row || null;
            res.locals.user = req.user;
            console.log(`[AUTH] User: ${req.user ? req.user.username : "null"}, Admin: ${req.is_admin}`);
            next();
        });
    } else {
        req.user = null;
        res.locals.user = null;
        console.log(`[AUTH] User: null, Admin: ${req.is_admin}`);
        next();
    }
});

app.get("/register", (req, res) => {
    res.render("register", { error: null });
});

app.post("/register", (req, res) => {
    const username = (req.body.username || "").trim();
    const password = (req.body.password || "").trim();

    if (!username || !password) {
        return res.render("register", {
            error: "Username and password required",
        });
    }

    const hash = hashPassword(password);
    db.run(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        [username, hash],
        function (err) {
            if (err) {
                return res.render("register", {
                    error: "Username already taken",
                });
            }
            // Auto-login
            res.setHeader(
                "Set-Cookie",
                `token=${makeToken(this.lastID)}; Path=/; HttpOnly`,
            );
            res.redirect("/");
        },
    );
});

app.get("/login", (req, res) => {
    res.render("login", { error: null });
});

app.post("/login", (req, res) => {
    const username = (req.body.username || "").trim();
    const password = (req.body.password || "").trim();
    const hash = hashPassword(password);

    db.get(
        "SELECT * FROM users WHERE username = ? AND password_hash = ?",
        [username, hash],
        (err, row) => {
            if (err || !row) {
                return res.render("login", { error: "Invalid credentials" });
            }
            res.setHeader(
                "Set-Cookie",
                `token=${makeToken(row.id)}; Path=/; HttpOnly`,
            );
            res.redirect("/");
        },
    );
});

app.get("/logout", (req, res) => {
    res.setHeader("Set-Cookie", "token=; Path=/; HttpOnly; Max-Age=0");
    res.redirect("/");
});

app.get("/", (req, res) => {
    if (!req.user && !req.is_admin) return res.redirect("/login");

    if (req.is_admin) {
        db.all("SELECT * FROM tasks ORDER BY id DESC", [], (err, rows) => {
            if (err) return res.status(500).send("Database error");
            res.render("index", { tasks: rows });
        });
    } else {
        db.all(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY id DESC",
            [req.user.id],
            (err, rows) => {
                if (err) return res.status(500).send("Database error");
                res.render("index", { tasks: rows });
            },
        );
    }
});

app.get("/task/:id", (req, res) => {
    if (!req.user && !req.is_admin) return res.redirect("/login");
    db.get("SELECT * FROM tasks WHERE id = ?", [req.params.id], (err, row) => {
        if (err || !row) return res.status(404).send("Task not found");
        if (!req.is_admin && row.user_id !== req.user.id) {
            return res.status(403).send("Access denied");
        }
        res.render("task", { task: row });
    });
});

app.post("/task/new", (req, res) => {
    if (!req.user) return res.status(401).send("Login required");

    const { title, description } = req.body;

    if (!title || !description) {
        return res.status(400).send("Title and description required");
    }

    let hasAttachment = 0;
    let attachmentId = null;
    let attachmentName = null;

    if (req.files && req.files.attachment) {
        const file = req.files.attachment;

        if (file.mimetype !== "text/plain") {
            return res
                .status(400)
                .send(
                    "Only text/plain attachments are allowed for security reasons!",
                );
        }

        attachmentId = crypto.randomBytes(16).toString("hex");
        attachmentName =
            sanitizeFilename(file.name || "file.txt") || "file.txt";
        hasAttachment = 1;

        file.mv(path.join(UPLOAD_DIR, attachmentId), (err) => {
            if (err) console.error(err);
        });
    }

    db.run(
        "INSERT INTO tasks (user_id, title, description, has_attachment, attachment_id, attachment_name) VALUES (?, ?, ?, ?, ?, ?)",
        [
            req.user.id,
            title,
            description,
            hasAttachment,
            attachmentId,
            attachmentName,
        ],
        function (err) {
            if (err) return res.status(500).send("Database error");
            res.redirect("/");
        },
    );
});

app.get("/task/:id/{*path}", serveAttachment);

function serveAttachment(req, res) {
    if (!req.user && !req.is_admin) return res.redirect("/login");
    db.get(
        "SELECT attachment_id, attachment_name, has_attachment, user_id FROM tasks WHERE id = ?",
        [req.params.id],
        (err, row) => {
            if (err || !row || !row.has_attachment)
                return res.status(404).send("Attachment not found");
            if (!req.is_admin && row.user_id !== req.user.id)
                return res.status(403).send("Access denied");

            const filePath = path.join(UPLOAD_DIR, row.attachment_id);
            if (!fs.existsSync(filePath))
                return res.status(404).send("Attachment file missing");

            res.setHeader("Content-Type", "text/plain; charset=utf-8");
            res.sendFile(filePath);
        },
    );
}

app.get("/stats", (req, res) => {
    if (!req.user && !req.is_admin) return res.redirect("/login");
    res.render("stats");
});

app.get("/api/statistics", (req, res) => {
    db.get("SELECT COUNT(*) as count FROM tasks", (err, row) => {
        if (err) return res.status(500).json({ error: "db error" });
        res.json({ count: row.count });
    });
});

app.get("/api/secret", (req, res) => {
    if (!req.is_admin) {
        return res.status(403).send("Admin access only");
    }

    res.setHeader("X-Secret-Response", "1");
    res.send(FLAG);
});

app.get("/report", (req, res) => {
    if (!req.user && !req.is_admin) return res.redirect("/login");
    res.render("report");
});

app.post("/report", (req, res) => {
    if (!req.user) return res.status(401).send("Login required");
    const { url } = req.body;

    if (!url || !url.startsWith("http://127.0.0.1:8080/")) {
        return res.status(400).send("Invalid URL. Bot only visits http://127.0.0.1:8080/");
    }

    console.log(`[BOT] Visiting: ${url}`);
    const botProcess = spawn("node", [path.join(__dirname, "bot.js"), url]);

    botProcess.stdout.on("data", (data) =>
        console.log(`[BOT stdout]: ${data}`),
    );
    botProcess.stderr.on("data", (data) =>
        console.error(`[BOT stderr]: ${data}`),
    );
    botProcess.on("close", (code) =>
        console.log(`[BOT] Finished with code ${code}`),
    );

    res.send("Admin will review your link shortly.");
});

app.listen(port, "0.0.0.0", () => {
    console.log(`App listening on port ${port}`);
});
