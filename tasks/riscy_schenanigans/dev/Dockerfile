FROM debian@sha256:46ce7bb2760291cd6a422136678e9797a012049a83fddc7efc8206e6ef7544c2

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /verilator

RUN apt update && apt install -y --no-install-recommends \
    verilator \
    g++ \
    make \
    git \
    python3 \
    perl \
    ca-certificates \
    neovim \
    bash \
    gcc-riscv64-unknown-elf \
    picolibc-riscv64-unknown-elf \
    wget 

RUN wget "https://drive.syntacore.com/s/8Atb2bcYjZS8eHE/download?path=/2025/2025.12&files=sc-dt-2025.12.tar.gz" --output-document /verilator/sc-dt.tar.gz
RUN cd /verilator && tar xvf sc-dt.tar.gz
COPY scr1 /verilator/scr1/.
ENV PATH=/verilator/sc-dt/riscv-gcc/bin:$PATH
RUN cd /verilator/scr1 && make

CMD ["/bin/bash"]

