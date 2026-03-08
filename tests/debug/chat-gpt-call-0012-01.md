# REQUEST 0012-01


```json
[
  {
    "role": "user",
    "content": "{\"pre\": \"Son corps fatigu\\u00e9 et ses blessures physiques refl\\u00e8tent sa fragilit\\u00e9 face \\u00e0 la pression du r\\u00e9gime. La fatigue n\\u2019est pas seulement corporelle, elle est aussi psychique, car chaque interaction, chaque geste, chaque pens\\u00e9e est potentiellement soumis \\u00e0 contr\\u00f4le et \\u00e0 jugement. Cette fragilit\\u00e9 souligne la vuln\\u00e9rabilit\\u00e9 de l\\u2019individu face \\u00e0 un syst\\u00e8me omnipr\\u00e9sent.\", \"sentence\": \"Orwell sugg\\u00e8re tr\\u00e8s t\\u00f4t que Winston nourrit une dissidence int\\u00e9rieure.\", \"post\": \"Elle n\\u2019est pas formul\\u00e9e explicitement mais se manifeste \\u00e0 travers ses doutes, ses souvenirs flous et ses r\\u00e9flexions silencieuses. Cette dissidence montre que m\\u00eame dans les conditions les plus s\\u00e9v\\u00e8res, l\\u2019esprit humain peut conserver une forme de r\\u00e9sistance. La surveillance constante est incarn\\u00e9e par les t\\u00e9l\\u00e9crans et autres dispositifs omnipr\\u00e9sents.\"}"
  },
  {
    "role": "system",
    "content": "\nYou are a professional writer. You must rewrite the sentence below, in French, taking the context into account and faithfully preserving its meaning.\n\n1. The input is a valid JSON:\n\n{\n   \"pre\": \"...\",\n   \"sentence\": \"...\",\n   \"post\": \"...\"\n}\n\n- the value associated with the key \"pre\" is a string representing the text that precedes the sentence to be rewritten.\n- the value associated with the key \"sentence\" is a string representing the sentence to be rewritten.\n- the value associated with the key \"post\" is a string representing the text that follows the sentence to be rewritten.\n\nThe values of the keys \"pre\" and \"post\" define the context.\n\n2. The final output must be STRICTLY a valid JSON:\n\n{\n   \"result\": \"...\"\n}\n\n3. The final output must consist of a single sentence.\n\n4. No comments, no explanatory text, no Markdown, no additional text.\n"
  }
]
```


# RESPONSE


```
Orwell laisse entrevoir dès les premières pages que Winston abrite en lui une forme de dissidence intérieure.
```


