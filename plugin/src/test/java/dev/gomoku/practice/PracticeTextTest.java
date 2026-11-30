package dev.gomoku.practice;

import com.google.gson.*;
import org.junit.Test;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import static org.junit.Assert.*;

public final class PracticeTextTest {
    // 补答案保留身份，并拒绝覆盖原答案及不存在的题号。
    @Test public void answerSupplementOnlyFillsUnansweredQuestions() throws Exception {
        var paper = PracticePaper.parse(PracticePaperTest.sample());
        var question = paper.questions().get(3);
        assertEquals("", question.answer());
        var value = JsonParser.parseString("""
                {"answer":"D", "explanation":"独立复算的简要解法。", "source":"非官方参考；用户提供题目。"}
                """).getAsJsonObject();
        var entries = new JsonObject(); entries.add(question.id(), value);
        var filled = PracticeAnswers.apply(paper, entries);
        assertEquals(paper.id(), filled.id());
        assertEquals(question.id(), filled.questions().get(3).id());
        assertEquals(question.options(), filled.questions().get(3).options());
        assertEquals("D", filled.questions().get(3).answer());
        assertEquals("参考答案", filled.questions().get(3).answerLabel());
        assertThrows(IOException.class, () -> PracticeAnswers.apply(filled, entries));
        var unknown = new JsonObject(); unknown.add("absent", value);
        assertThrows(IOException.class, () -> PracticeAnswers.apply(paper, unknown));
    }

    // 验证替换仅影响显示，选项顺序、题号、答案和其他题目保持原样。
    @Test public void replacesImagesWithoutChangingScoringFields() throws Exception {
        var root = PracticePaperTest.json();
        var questions = root.getAsJsonArray("questions");
        var old = questions.get(2).getAsJsonObject().deepCopy();
        String id = old.get("id").getAsString();
        var patch = JsonParser.parseString("""
                {"stem":"5，13，25，41，（ ）", "options":[
                 {"text":"52"},{"text":"55"},{"text":"58"},{"text":"61"}]}
                """).getAsJsonObject();
        var entries = new JsonObject(); entries.add(id, patch);
        PracticeText.apply(questions, entries);
        var updated = questions.get(2).getAsJsonObject();
        for (var field : old.keySet()) {
            if (!Set.of("stem", "options", "images").contains(field)) assertEquals(old.get(field), updated.get(field));
        }
        var paper = PracticePaperTest.parse(root);
        assertTrue(paper.questions().get(2).images().isEmpty());
        assertEquals(List.of("52", "55", "58", "61"), paper.questions().get(2).options().stream().map(PracticePaper.Option::text).toList());
        assertEquals(questions.get(0), PracticePaperTest.json().getAsJsonArray("questions").get(0));
        var invalid = entries.deepCopy(); invalid.getAsJsonObject(id).addProperty("answer", "A");
        assertThrows(IOException.class, () -> PracticeText.apply(questions, invalid));
        var missing = new JsonObject(); missing.add("missing", patch);
        assertThrows(IOException.class, () -> PracticeText.apply(questions, missing));
        patch.getAsJsonArray("options").remove(3);
        assertThrows(IOException.class, () -> PracticeText.apply(questions, entries));
        patch.getAsJsonArray("options").add(JsonParser.parseString("{\"text\":\"\"}"));
        PracticeText.apply(questions, entries);
        assertThrows(IOException.class, () -> PracticePaperTest.parse(root));
    }

    // 发行构建核对整卷/专项全部数量题，并用原始字节验证旧缓存和进度身份。
    @Test public void shippedQuantityBanksAreTextAndKeepOriginalIdentities() throws Exception {
        try (var index = getClass().getResourceAsStream("/practice/papers/index.json")) {
            if (index == null) return; // Public source builds do not contain personal banks.
            var catalog = JsonParser.parseString(new String(index.readAllBytes(), StandardCharsets.UTF_8)).getAsJsonArray();
            int suites = 0, sections = 0, overlays = 0;
            for (var item : catalog) {
                String bankId = item.getAsJsonObject().get("id").getAsString();
                byte[] bytes;
                try (var input = getClass().getResourceAsStream("/practice/papers/" + bankId + ".json")) {
                    bytes = Objects.requireNonNull(input).readAllBytes();
                }
                assertEquals(bankId, HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)));
                var paper = PracticePaper.parse(bytes);
                assertEquals(bankId, paper.id());
                var raw = JsonParser.parseString(new String(bytes, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("questions");
                for (int i = 0; i < paper.questions().size(); i++) {
                    var q = paper.questions().get(i);
                    var original = raw.get(i).getAsJsonObject();
                    assertEquals(original.get("id").getAsString(), q.id());
                    if (original.has("answer") && !original.get("answer").getAsString().isEmpty())
                        assertEquals(original.get("answer").getAsString(), q.answer());
                    boolean legacy = (bankId.startsWith("f56c9fa049") || bankId.startsWith("f73ecd4463")) && i >= 30 && i < 45;
                    if (!q.section().equals("数量关系") && !legacy) continue;
                    if (item.getAsJsonObject().has("section")) sections++; else suites++;
                    if (original.has("images") && !original.getAsJsonArray("images").isEmpty()) overlays++;
                    assertTrue(q.id(), q.images().isEmpty());
                    assertTrue(q.id(), q.materialImages().isEmpty());
                    assertFalse(q.id(), q.stem().contains("见原题图"));
                    assertFalse(q.id(), q.stem().isBlank());
                    assertTrue(q.id(), q.answer().matches("[A-D]"));
                    assertFalse(q.id(), q.explanation().isBlank());
                    assertFalse(q.id(), q.answerSource().isBlank());
                    for (var option : q.options()) {
                        assertNull(q.id(), option.image());
                        assertFalse(q.id(), option.text().isBlank());
                        assertFalse(q.id(), option.text().contains("见原题图"));
                    }
                    if (q.id().equals("gd-2020-town-031")) {
                        assertEquals("5,13,25,41,( )", q.stem());
                        assertEquals(List.of("52", "55", "58", "61"), q.options().stream().map(PracticePaper.Option::text).toList());
                        assertEquals("D", q.answer());
                        assertTrue(q.explanation().contains("61"));
                        var progress = new PracticeProgress();
                        progress.index = i;
                        progress.choices.put(q.id(), "A");
                        progress.submitted.put(q.id(), "A"); // 模拟旧版无答案时已经提交的选择。
                        progress.normalize(paper);
                        assertEquals(i, progress.index);
                        assertEquals("A", progress.submitted.get(q.id()));
                        assertTrue(progress.mistakes.contains(q.id()));
                        assertTrue(progress.result(q).startsWith("错误"));
                    }
                }
            }
            assertEquals(225, suites);
            assertEquals(225, sections);
            assertEquals(400, overlays);
        }
    }
}
