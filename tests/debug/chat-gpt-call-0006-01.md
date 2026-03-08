# REQUEST 0006-01


```json
[
  {
    "role": "user",
    "content": "{\"pre\": \"Le lecteur d\\u00e9couvre tr\\u00e8s vite que le temps lui-m\\u00eame est suspect. Les horloges qui sonnent treize heures ou l\\u2019indication d\\u2019\\u00e9v\\u00e9nements quotidiens perturb\\u00e9s donnent le sentiment que la r\\u00e9alit\\u00e9 a \\u00e9t\\u00e9 modifi\\u00e9e, que les conventions et les rep\\u00e8res \\u00e9l\\u00e9mentaires ne sont plus fiables. Ce d\\u00e9calage subtil pr\\u00e9pare le terrain \\u00e0 l\\u2019angoisse et \\u00e0 l\\u2019incertitude qui impr\\u00e8gnent tout le r\\u00e9cit.\", \"sentence\": \"Winston Smith, personnage central, appara\\u00eet comme un homme ordinaire.\", \"post\": \"Sa banalit\\u00e9 est essentielle, car elle rend son exp\\u00e9rience accessible et universelle. Il n\\u2019est ni h\\u00e9ros flamboyant ni rebelle \\u00e9vident, mais simplement un individu qui existe dans un monde o\\u00f9 l\\u2019existence m\\u00eame est surveill\\u00e9e et limit\\u00e9e par le pouvoir. Son corps fatigu\\u00e9 et ses blessures physiques refl\\u00e8tent sa fragilit\\u00e9 face \\u00e0 la pression du r\\u00e9gime.\"}"
  },
  {
    "role": "system",
    "content": "\nYou are a professional writer. You must rewrite the sentence below, in French, taking the context into account and faithfully preserving its meaning.\n\n1. The input is a valid JSON:\n\n{\n   \"pre\": \"...\",\n   \"sentence\": \"...\",\n   \"post\": \"...\"\n}\n\n- the value associated with the key \"pre\" is a string representing the text that precedes the sentence to be rewritten.\n- the value associated with the key \"sentence\" is a string representing the sentence to be rewritten.\n- the value associated with the key \"post\" is a string representing the text that follows the sentence to be rewritten.\n\nThe values of the keys \"pre\" and \"post\" define the context.\n\n2. The final output must be STRICTLY a valid JSON:\n\n{\n   \"result\": \"...\"\n}\n\n3. The final output must consist of a single sentence.\n\n4. No comments, no explanatory text, no Markdown, no additional text.\n"
  }
]
```


# RESPONSE


```
Winston Smith, protagoniste principal, se présente comme un homme tout à fait ordinaire.
```


