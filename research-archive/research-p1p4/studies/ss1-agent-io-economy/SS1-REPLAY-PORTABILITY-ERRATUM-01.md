# SS1 Replay Portability Erratum 01

During the independent Linux replay of reviewer-revision commit `8179c1a`, all
simulated statistics, all three CSV artifacts, and all 13 validator checks
matched. The new JSON outputs differed only because Python translated `\n` to
CRLF on Windows while Linux retained LF. No field, rejection count, rate,
decision, or scientific conclusion differed.

The writers now emit explicit UTF-8 bytes with LF line endings for the power
summary, primary-size validation, and validator record. A study-scoped
`.gitattributes` file preserves those LF bytes in Git archives. This is a
reproducibility-only correction: it changes no simulation seed, statistical
procedure, design parameter, admission threshold, or authorization state.
