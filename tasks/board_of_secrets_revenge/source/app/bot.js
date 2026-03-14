const puppeteer = require("puppeteer-core");

const ADMIN_COOKIE = process.env.ADMIN_COOKIE || "s3cr3t_4dm1n_c00k13";
const BOT_TIMEOUT = parseInt(process.env.BOT_TIMEOUT || "8000", 10);
const APP_HOST = process.env.APP_HOST || "127.0.0.1";

const url = process.argv[2];

if (!url) {
    console.error("Usage: node bot.js <url>");
    process.exit(1);
}

(async () => {
    let browser;
    try {
        browser = await puppeteer.launch({
            headless: "new",
            args: [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
            ],
            executablePath: "/usr/bin/chromium",
        });

        const page = await browser.newPage();

        await page.setCookie({
            name: "session",
            value: ADMIN_COOKIE,
            domain: APP_HOST,
            path: "/",
            httpOnly: false,
        });

        console.log(`[BOT] Navigating to: ${url}`);
        await page.goto(url, {
            waitUntil: "networkidle2",
            timeout: BOT_TIMEOUT,
        });

        await new Promise((r) => setTimeout(r, 5000));

        console.log("[BOT] Page name:", page.name);

        console.log("[BOT] Done.");
    } catch (err) {
        console.error("[BOT] Error:", err.message);
    } finally {
        if (browser) await browser.close();
    }
})();
