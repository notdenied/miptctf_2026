// hcc -o chall chall.HC

#define NULL            0
#define MAX_CHUNK_SIZE  0x1000

#define ST_OK              0
#define ST_BAD_CMD         1
#define ST_BAD_SIZE        2
#define ST_SLOT_USED       3
#define ST_SLOT_EMPTY      4
#define ST_ALLOC_FAILED    5
#define ST_IO              6

extern "c" I64 read(I64 fd, U8 *buf, I64 count);
extern "c" I64 write(I64 fd, U8 *buf, I64 count);

// If this seems strange to you, you can try using a normal chunk pointer (U8*) and see what happens XD
I64 g_chunk_addr;
I64 g_size;
I64 g_used;

U0 MemSet8(U8 *dst, I64 val, I64 n)
{
  I64 i;
  for (i = 0; i < n; i++)
    dst[i] = val;
}

I64 ReadFull(U8 *buf, I64 n)
{
  I64 got, r;

  got = 0;
  while (got < n) {
    r = read(0, buf + got, n - got);
    if (r <= 0)
      return got;
    got += r;
  }
  return got;
}

I64 WriteFull(U8 *buf, I64 n)
{
  I64 sent, r;

  sent = 0;
  while (sent < n) {
    r = write(1, buf + sent, n - sent);
    if (r <= 0)
      return sent;
    sent += r;
  }
  return sent;
}

U0 SendStatus(I64 code)
{
  U8 b[1];
  b[0] = code;
  WriteFull(b, 1);
}

I64 ReadByte(I64 *out)
{
  U8 b[1];

  if (ReadFull(b, 1) != 1)
    return 0;

  *out = b[0];
  return 1;
}

I64 ReadU32(I64 *out)
{
  U8 b[4];
  I64 v;

  if (ReadFull(b, 4) != 4)
    return 0;

  v = b[0];
  v += b[1] << 8;
  v += b[2] << 16;
  v += b[3] << 24;

  *out = v;
  return 1;
}

I64 ValidSize(I64 size)
{
  return size > 0 && size <= MAX_CHUNK_SIZE;
}

U8 *GetChunk()
{
  U8 *p;
  p = g_chunk_addr;
  return p;
}

U0 SetChunk(U8 *p)
{
  g_chunk_addr = p;
}

U0 ClearChunk()
{
  g_chunk_addr = 0;
}

U0 Init()
{
  g_chunk_addr = 0;
  g_size = 0;
  g_used = 0;
}

U0 AllocateChunk()
{
  I64 size;
  U8 *p;

  if (!ReadU32(&size)) {
    SendStatus(ST_IO);
    return;
  }

  if (!ValidSize(size)) {
    SendStatus(ST_BAD_SIZE);
    return;
  }

  if (g_used != 0) {
    SendStatus(ST_SLOT_USED);
    return;
  }

  p = MAlloc(size);
  if (p == NULL) {
    SendStatus(ST_ALLOC_FAILED);
    return;
  }

  SetChunk(p);
  g_size = size;
  g_used = 1;

  SendStatus(ST_OK);
}

U0 ReallocateChunk()
{
  I64 size;
  U8 *p;

  if (!ReadU32(&size)) {
    SendStatus(ST_IO);
    return;
  }

  if (!ValidSize(size)) {
    SendStatus(ST_BAD_SIZE);
    return;
  }

  if (g_used == 0) {
    SendStatus(ST_SLOT_EMPTY);
    return;
  }

  p = GetChunk();
  p = ReAlloc(p, size);
  if (p == NULL) {
    SendStatus(ST_ALLOC_FAILED);
    return;
  }

  SetChunk(p);
  g_size = size;
  g_used = 1;

  SendStatus(ST_OK);
}

U0 ReadChunk()
{
  U8 *p;

  if (g_used == 0) {
    SendStatus(ST_SLOT_EMPTY);
    return;
  }

  p = GetChunk();

  SendStatus(ST_OK);
  WriteFull(p, g_size);
}

U0 WriteChunk()
{
  U8 *p;

  if (g_used == 0) {
    SendStatus(ST_SLOT_EMPTY);
    return;
  }

  p = GetChunk();

  if (ReadFull(p, g_size) != g_size) {
    SendStatus(ST_IO);
    return;
  }

  SendStatus(ST_OK);
}

U0 DeleteChunk()
{
  U8 *p;

  if (g_used == 0) {
    SendStatus(ST_SLOT_EMPTY);
    return;
  }

  p = GetChunk();

  Free(p);

  ClearChunk();
  g_size = 0;
  g_used = 0;

  SendStatus(ST_OK);
}

U0 Main()
{
  I64 cmd;

  Init();

  while (1) {
    if (!ReadByte(&cmd))
      return;

    if (cmd == 1)
      AllocateChunk();
    else if (cmd == 2)
      ReallocateChunk();
    else if (cmd == 3)
      ReadChunk();
    else if (cmd == 4)
      WriteChunk();
    else if (cmd == 5)
      DeleteChunk();
    else
      SendStatus(ST_BAD_CMD);
  }
}

Main;
