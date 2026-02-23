// Environment variables injected via envsubst at container start
window.ENV = {
  CTF_NAME:    "${CTF_NAME}",
  QUALS_DATE:  "${QUALS_DATE}",
  FINALS_DATE: "${FINALS_DATE}",
  BOARD_URL:   "${BOARD_URL}"
};
