# REQUEST 0001-02


```json
[
  {
    "role": "user",
    "content": "{\"pre\": \"Le roman 1984 commence par une atmosph\\u00e8re pesante et oppressante, dans laquelle chaque d\\u00e9tail du quotidien semble charg\\u00e9 d\\u2019un malaise latent.\", \"sentence\": \"L\\u2019ouverture sur une ville grise et froide installe imm\\u00e9diatement une impression de stagnation et de d\\u00e9solation, o\\u00f9 le monde est \\u00e0 la fois familier et profond\\u00e9ment inqui\\u00e9tant.\", \"post\": \"Chaque \\u00e9l\\u00e9ment du d\\u00e9cor contribue \\u00e0 rendre palpable la mainmise du pouvoir sur le quotidien. Le lecteur d\\u00e9couvre tr\\u00e8s vite que le temps lui-m\\u00eame est suspect. Les horloges qui sonnent treize heures ou l\\u2019indication d\\u2019\\u00e9v\\u00e9nements quotidiens perturb\\u00e9s donnent le sentiment que la r\\u00e9alit\\u00e9 a \\u00e9t\\u00e9 modifi\\u00e9e, que les conventions et les rep\\u00e8res \\u00e9l\\u00e9mentaires ne sont plus fiables.\"}"
  },
  {
    "role": "system",
    "content": "\nYou are a professional writer. You must rewrite the sentence below, in French, taking the context into account and faithfully preserving its meaning.\n\n1. The input is a valid JSON:\n\n{\n   \"pre\": \"...\",\n   \"sentence\": \"...\",\n   \"post\": \"...\"\n}\n\n- the value associated with the key \"pre\" is a string representing the text that precedes the sentence to be rewritten.\n- the value associated with the key \"sentence\" is a string representing the sentence to be rewritten.\n- the value associated with the key \"post\" is a string representing the text that follows the sentence to be rewritten.\n\nThe values of the keys \"pre\" and \"post\" define the context.\n\n2. The final output must be STRICTLY a valid JSON:\n\n{\n   \"result\": \"...\"\n}\n\n3. The final output must consist of a single sentence.\n\n4. No comments, no explanatory text, no Markdown, no additional text.\n"
  }
]
```


# RESPONSE


```
L’ouverture sur une ville glaciale et décolorée instaure d’emblée un sentiment de stagnation et de désolation, où l’univers décrit demeure familier tout en se révélant profondément inquiétant.
```


