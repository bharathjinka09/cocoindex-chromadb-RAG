# Incremental Indexing

CocoIndex tracks source changes so unchanged chunks are not re-embedded.
Only new, modified, or deleted files trigger delta updates in the target index.
