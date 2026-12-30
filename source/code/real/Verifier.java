// From github.com/tatsat3mutee/grounded-rag (MIT), generation/GroundingVerifier.java, shortened
Set<String> unsupported = new LinkedHashSet<>();
Matcher nums = NUMBER.matcher(CITATION.matcher(answer)
        .replaceAll(" "));
while (nums.find()) {
    String raw = nums.group();
    String n = normaliseNumbers(raw);               // "1,250.00" is "1250"
    if (n.length() < 2 && !raw.contains("."))
        continue;                                   // "step 1" is too noisy to police
    if (!appearsIn(evidenceText, n)) unsupported.add(raw);
}
boolean refusal = REFUSAL.matcher(answer).find();   // "I don't know", "couldn't find"
boolean grounded = invalid.isEmpty() && unsupported.isEmpty()
        && (refusal || !valid.isEmpty());           // it cites something, or says it can't
