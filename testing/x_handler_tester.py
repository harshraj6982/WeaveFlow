# File: testing/test_main_workflow.py
import sys, os
sys.path.append(os.path.abspath("src"))

import pytest
from unittest.mock import patch
from main import main

@pytest.mark.integration
@patch("main.find_next_ready_headline")
@patch("main.generate_content_from_gemini")
@patch("main.update_generated_content")
@patch("main.post_to_x")
def test_main_post_flow(mock_post_to_x, mock_update_sheet, mock_gemini, mock_find_headline):
    """
    ✅ Integration test for main.py:
    Verifies that data flows correctly between handlers and
    that post_to_x() receives valid, tweetable content.
    """

    # --- Mock dependent functions ---
    mock_find_headline.return_value = (2, ["1", "2025-11-05", "How AI Learns", "", "", "ready"])
    mock_gemini.return_value = ("How AI Learns", "AI learns through pattern recognition and optimization.", "#AI #Learning #Tech")
    mock_update_sheet.return_value = True
    mock_post_to_x.return_value = {"status": "success", "tweet_id": "1986123456789012345"}

    # --- Run workflow ---
    main()

    # --- Validations ---
    mock_find_headline.assert_called_once()
    mock_gemini.assert_called_once()
    mock_update_sheet.assert_called_once()
    mock_post_to_x.assert_called_once()

    args, _ = mock_post_to_x.call_args
    headline, summary, tags = args

    print("\n✅ post_to_x() called with:")
    print("Headline:", headline)
    print("Summary:", summary)
    print("Tags:", tags)

    assert isinstance(headline, str) and len(headline) > 0, "❌ Headline should be a string."
    assert isinstance(summary, str) and len(summary) > 0, "❌ Summary should be a string."
    assert isinstance(tags, str) and len(tags) > 0, "❌ Tags should be a string."
