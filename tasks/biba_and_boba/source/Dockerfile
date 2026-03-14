# ============================================================
# 🦀 Stage 1: Build (максимально blazing fast)
# ============================================================
FROM rust:1.88-slim AS builder

# Немного системных библиотек (openssl нужен reqwest)
RUN apt-get update && apt-get install -y \
    pkg-config \
    libssl-dev \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копируем манифесты отдельно — кэш docker, my beloved 💕
COPY Cargo.toml ./
COPY services/Cargo.toml services/Cargo.toml

# Копируем код
COPY services/src services/src

# Финальная сборка
RUN cargo build --release --bins

# ============================================================
# 🌸 Stage 2: Runtime (минимальный и миленький)
# ============================================================
FROM debian:bookworm-slim

# CA-серты для HTTPS
RUN apt-get update && apt-get install -y \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копируем бинарники
COPY --from=builder /app/target/release/biba /usr/local/bin/biba
COPY --from=builder /app/target/release/boba /usr/local/bin/boba

EXPOSE 8080 8081

ENV FLAG="MIPT{y3t_an0th3r_s1d3_ch4nn3l_915d74cd2e_6aaf77386cafd6a1687f0ed972cc48c0}"

# Немного магии ✨
CMD sh -c 'export SECRET=SECRET$(cat /dev/urandom | tr -dc "0-9" | head -c10) && echo "Generated secret: $SECRET" && (biba & boba & wait)'
