import os;

walker IdeaGen {
    has base_url: str = "http://127.0.0.1:8011";
    has topic: str = "digital hubs";
    has audience: str = "secondary school learners";
    has count: int = 3;
    has style: str = "concise, original, practical";

    can fetch() {
        // Build the command for the Python bridge
        let cmd = "python bridge_client.py " + base_url
                  + " " + str(count)
                  + " \"" + topic + "\""
                  + " \"" + audience + "\""
                  + " \"" + style + "\"";

        // Run it and print the numbered ideas returned by the bridge
        let output = std.sys.exec(cmd);
        std.out("🔥 MindSpark Ideas (" + str(count) + "):\n" + output);
    }

    // Entry point
    can start entry {
        fetch();
    }
}

with entry: __main__ {
    // tweak params here (or at runtime if you add args later)
    root spawn IdeaGen();
}

with entry: __main__ {
  root spawn IdeaGen(
    "http://127.0.0.1:8011",     // base_url
    "rural innovation",          // topic
    "youth entrepreneurs",       // audience
    5,                           // count
    "short, actionable, Kenya-focused" // style
  );
}

