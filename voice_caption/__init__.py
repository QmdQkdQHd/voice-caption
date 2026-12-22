"""Voice Caption: local-first desktop subtitles."""
import os

# Argos reads this on import. Its default splitter, Stanza, needs the network on every start.
os.environ["ARGOS_CHUNK_TYPE"] = "MINISBD"
