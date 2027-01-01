A Python answer can be technically correct for one release and misleading for another. I explored that problem by building RuntimeFork QA, a local documentation retrieval prototype that compares five Python minor versions before choosing whether to ask for the user's runtime.

The tricky part was that a removed API can still have a documentation page. I added an explicit removed-module evidence check rather than treating every indexed symbol as available.

I evaluated the approach against actual CPython interpreter probes: in a separate 156-condition diagnostic holdout, it matched the runtime-oracle answer or clarification decision in 152 cases (97.4%), compared with 140 (89.7%) for a version-specific lookup that falls back to the latest docs. It still missed two runtime-present symbols, so this is a documentation assistant, not a compatibility guarantee.

Built with AI assistance as part of my AI engineering portfolio. It includes a local UI, JSON API, reproducible evaluation, tests and Docker support.

GitHub: https://github.com/Sajidkhan100/runtimefork-qa

#AgenticAI #RAG #Python #AIEngineering
