def test_t0210_14():
    from meeting_notes.commitments import find_commitments
    t = ("Ivy: I won't be here next time, but I'll send my notes to Ruth before the meeting.\nKarl: I'll book the tent, and I'll call the school.\n"
         "Ruth: It is late, so I'll be quick.\nSam: I'll order tea, coffee and cake.")
    found = [(c["owner"], c["task"], c["quote"]) for c in find_commitments(t)]
    assert found == [("Ivy", "Send my notes to Ruth before the meeting", "I won't be here next time, but I'll send my notes to Ruth before the meeting."),
                     ("Karl", "Book the tent", "I'll book the tent, and I'll call the school."),
                     ("Karl", "Call the school", "I'll book the tent, and I'll call the school."),
                     ("Sam", "Order tea, coffee and cake", "I'll order tea, coffee and cake.")], found
