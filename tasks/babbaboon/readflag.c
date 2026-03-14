#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
  int fd = open("/app/flag.txt", O_RDONLY);
  if (fd < 0)
  {
    perror("open");
    return 1;
  }

  char buf[256] = "";
  ssize_t n = read(fd, buf, sizeof(buf) - 1);
  if (n < 0)
  {
    perror("read");
    return 1;
  }

  if (write(STDOUT_FILENO, buf, n) < 0)
  {
    perror("write");
    return 1;
  }
  
  return 0;
}
