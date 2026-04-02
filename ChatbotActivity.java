// ChatbotActivity.java — FreshSense AI Chatbot Screen
package com.solvesphere.freshsense.chatbot;

import android.os.Bundle;
import android.view.View;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import org.json.JSONObject;
import java.io.IOException;
import org.json.JSONException;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import okhttp3.*;

public class ChatbotActivity extends AppCompatActivity {

    private static final String API_URL    = "http://10.0.2.2:5001/chat"; // use your server IP on device
    private static final MediaType JSON    = MediaType.get("application/json; charset=utf-8");

    private final OkHttpClient  http       = new OkHttpClient();
    private final List<ChatMessage> msgs   = new ArrayList<>();
    private ChatAdapter adapter;
    private RecyclerView rv;
    private EditText etInput;
    private final String sessionId = UUID.randomUUID().toString();

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_chatbot);

        rv      = findViewById(R.id.rvChat);
        etInput = findViewById(R.id.etInput);
        ImageButton btnSend = findViewById(R.id.btnSend);

        adapter = new ChatAdapter(msgs);
        rv.setLayoutManager(new LinearLayoutManager(this));
        rv.setAdapter(adapter);

        // Greet + daily tip on open
        addBotMessage("👋 Hi! I'm FreshSense AI — your fruit freshness assistant.\nType 'help' to see what I can do!");
        sendToApi("daily tip", false);   // silently fetch today's tip

        btnSend.setOnClickListener(v -> {
            String text = etInput.getText().toString().trim();
            if (text.isEmpty()) return;
            etInput.setText("");
            addUserMessage(text);
            sendToApi(text, true);
        });
    }

    private void addUserMessage(String text) {
        msgs.add(new ChatMessage(text, ChatMessage.TYPE_USER));
        adapter.notifyItemInserted(msgs.size() - 1);
        rv.scrollToPosition(msgs.size() - 1);
    }

    private void addBotMessage(String text) {
        runOnUiThread(() -> {
            msgs.add(new ChatMessage(text, ChatMessage.TYPE_BOT));
            adapter.notifyItemInserted(msgs.size() - 1);
            rv.scrollToPosition(msgs.size() - 1);
        });
    }

    private void sendToApi(String message, boolean showTyping) {
        if (showTyping) addBotMessage("⏳ Thinking...");

        new Thread(() -> {
            try {
                JSONObject body = new JSONObject();
                body.put("message", message);
                body.put("session_id", sessionId);

                Request req = new Request.Builder()
                        .url(API_URL)
                        .post(RequestBody.create(JSON, body.toString()))
                        .build();

                try (Response res = http.newCall(req).execute()) {
                    String raw = "{}";
                    if (res.body() != null) {
                        raw = res.body().string();
                    }
                    JSONObject json = new JSONObject(raw);
                    String reply = json.optString("reply", "⚠️ No response from server.");

                    // Remove "Thinking..." bubble
                    if (showTyping) {
                        runOnUiThread(() -> {
                            if (!msgs.isEmpty() && msgs.get(msgs.size()-1).getText().equals("⏳ Thinking...")) {
                                msgs.remove(msgs.size()-1);
                                adapter.notifyItemRemoved(msgs.size());
                            }
                        });
                    }
                    addBotMessage(reply);
                } catch (IOException e) {
                    if (showTyping) runOnUiThread(() -> {
                        if (!msgs.isEmpty()) {
                            int removedIndex = msgs.size() - 1;
                            msgs.remove(removedIndex);
                            adapter.notifyItemRemoved(removedIndex);
                        }
                    });
                    addBotMessage("⚠️ Network error. Is the server running?");
                } catch (JSONException e) {
                    if (showTyping) runOnUiThread(() -> {
                        if (!msgs.isEmpty()) {
                            int removedIndex = msgs.size() - 1;
                            msgs.remove(removedIndex);
                            adapter.notifyItemRemoved(removedIndex);
                        }
                    });
                    addBotMessage("⚠️ Unexpected response from server. Please try again.");
                }
            }
        }).start();
    }
}
