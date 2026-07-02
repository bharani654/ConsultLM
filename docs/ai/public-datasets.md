# Public Dataset References

This document lists public datasets that may be useful for research, baseline comparisons, taxonomy inspiration, or pretraining experiments.

These datasets should not replace consultation-specific human-labeled data. Before use, verify the current license, terms, privacy expectations, and domain fit.

## Candidate Datasets

### UCI Sentiment Labelled Sentences

Source: [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences)

Use case:

- Simple positive and negative sentiment baseline reference.
- Small-scale testing of dataset import assumptions.

Notes:

- UCI describes the dataset as 3,000 text instances labeled positive or negative.
- The source domains are IMDB, Amazon, and Yelp, so the text is not consultation-specific.
- The UCI page lists the license as Creative Commons Attribution 4.0.

### Stanford Sentiment Treebank

Source: [Stanford NLP Sentiment Treebank](https://nlp.stanford.edu/sentiment/treebank.html)

Use case:

- Sentiment research reference.
- Inspiration for fine-grained sentiment scales.

Notes:

- Stanford describes sentiment ratings on a scale from most negative to most positive.
- The language is movie-review oriented, not consultation-comment oriented.

### CFPB Consumer Complaint Database

Source: [Consumer Financial Protection Bureau](https://www.consumerfinance.gov/data-research/consumer-complaints/)

Use case:

- Public complaint-style narratives with domain metadata.
- Topic and complaint-category inspiration.
- Potential adaptation for consultation-like dissatisfaction and recommendation patterns.

Notes:

- CFPB states that published complaint data is freely available to use, analyze, and build on.
- CFPB publishes consumer narratives when consumers opt to share them publicly and after steps to remove personal information.
- CFPB warns that complaints are not a statistical sample of all consumer experiences.

### Civil Comments

Source: [Google Civil Comments on Hugging Face](https://huggingface.co/datasets/google/civil_comments)

Use case:

- Comment-style text classification reference.
- Helpful for understanding moderation, toxicity, and sensitive language risks.

Notes:

- The dataset card lists the task as text classification and multi-label classification.
- The listed license is CC0 1.0.
- This dataset is not designed for consultation sentiment, so direct label transfer would be inappropriate.

### GoEmotions

Source: [Google Research GoEmotions on Hugging Face](https://huggingface.co/datasets/google-research-datasets/go_emotions)

Use case:

- Emotion taxonomy reference.
- Multi-label emotion annotation inspiration.

Notes:

- The dataset card describes 58k curated Reddit comments labeled for 27 emotion categories or neutral.
- The listed license is Apache 2.0.
- Reddit language differs from formal consultation comments, so adaptation requires careful review.

### Twitter US Airline Sentiment

Source: [Kaggle Twitter US Airline Sentiment](https://www.kaggle.com/datasets/crowdflower/twitter-airline-sentiment)

Use case:

- Short complaint and service sentiment reference.
- Useful for studying dissatisfaction categories and service-specific sentiment.

Notes:

- Kaggle datasets require checking the current dataset license and download terms before use.
- Tweets are short and platform-specific, so they should not be treated as consultation comments.

## Adaptation Rules

- Do not mix external datasets into the main ConsultLM dataset without a documented decision.
- Keep external data in `ai/data/external/`.
- Store source, license, download date, and transformation notes.
- Map external labels into ConsultLM labels only through documented mapping tables.
- Do not assume external sentiment labels capture consultation-specific meaning.
- Do not use external data containing unresolved personal data.
