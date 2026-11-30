package dev.gomoku.practice;

import com.google.gson.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Text transcriptions for exact shipped bank hashes; original IDs and answers stay intact. */
final class PracticeText {
    // 在原题库校验前载入文字转录，沿用原始文件哈希以保留进度和错题记录。
    static void apply(String hash, JsonArray questions) throws IOException {
        try (var input = PracticeText.class.getResourceAsStream("/practice/text/" + hash + ".json")) {
            if (input == null) return;
            byte[] bytes = input.readNBytes(512 * 1024 + 1);
            if (bytes.length > 512 * 1024) throw new IOException("文字转录文件过大。");
            apply(questions, JsonParser.parseString(new String(bytes, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (RuntimeException e) { throw new IOException("文字转录格式错误。", e); }
    }

    // 仅允许替换题干和同序选项；替换内容仍由 PracticePaper 执行完整校验。
    static void apply(JsonArray questions, JsonObject transcriptions) throws IOException {
        var remaining = new HashSet<>(transcriptions.keySet());
        for (var element : questions) {
            var question = element.getAsJsonObject();
            String id = question.get("id").getAsString();
            if (!transcriptions.has(id)) continue;
            var text = transcriptions.getAsJsonObject(id);
            if (!text.keySet().equals(Set.of("stem", "options"))
                    || text.getAsJsonArray("options").size() != question.getAsJsonArray("options").size())
                throw new IOException("文字转录字段或选项数量无效：" + id);
            for (var option : text.getAsJsonArray("options")) {
                if (!option.getAsJsonObject().keySet().equals(Set.of("text")))
                    throw new IOException("文字转录选项只能包含文字：" + id);
            }
            question.add("stem", text.get("stem").deepCopy());
            question.add("options", text.get("options").deepCopy());
            question.remove("images");
            remaining.remove(id);
        }
        if (!remaining.isEmpty()) throw new IOException("文字转录题号与原题库不匹配。");
    }
}
