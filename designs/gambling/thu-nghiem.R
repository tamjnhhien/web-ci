mo_phong <- function(seed, players, nights, spins, start, base, tableMax, strategy) {
  set.seed(seed, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")
  von <- rep(start, players); cuoc <- rep(base, players); het <- integer(players)
  M <- matrix(0L, players, nights + 1L); M[, 1L] <- von
  N <- matrix(0, 9L, nights + 1L); dat <- 0; lay <- 0; k <- 0L
  dem <- function() { s <- sort.int(von); q <- function(p) s[max(ceiling(players * p - 1e-9), 1)]
    c(sum(het == 0L), sum(von > start), sum(von) / players, q(.1), q(.5), q(.9), s[players], dat, lay) }
  N[, 1L] <- dem()
  for (d in seq_len(nights)) {
    for (i in seq_len(spins)) {
      k <- k + 1L
      thang <- sample.int(37L, players, replace = TRUE) <= 18L
      con <- het == 0L
      dat_van <- cuoc * con
      doi <- (2L * thang - 1L) * dat_van
      von <- von + doi; dat <- dat + sum(dat_van); lay <- lay - sum(doi)
      if (strategy == "MARTINGALE") { sau <- 2L * cuoc; sau[thang | sau > tableMax | sau > von] <- base; cuoc <- sau }
      het[con & von < base] <- k
    }
    M[, d + 1L] <- von; N[, d + 1L] <- dem()
  }
  list(M = as.integer(M), het = het, N = as.numeric(N))
}
dung <- function(start, base, nights, spins) {
  m <- start %/% base; v <- numeric(m + nights * spins + 2L); v[m + 1L] <- 1; K <- length(v); u <- (seq_len(K) - 1) * base
  o <- matrix(0, 2L, nights + 1L); o[, 1L] <- c(1, start)
  for (d in seq_len(nights)) { for (i in seq_len(spins)) { s <- v; s[1L] <- 0; v <- c(v[1L], numeric(K - 1L)) + c(0, s[-K]) * 18 / 37 + c(s[-1L], 0) * 19 / 37 }; o[, d + 1L] <- c(sum(v[-1L]), sum(v * u)) }
  as.numeric(o)
}
