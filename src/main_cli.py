from PlaylistManager import PlaylistManager
import argparse
import os
from datetime import datetime

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="YouTube playlist archiver."
    )

    pM = PlaylistManager()

    parser.add_argument(
        "--mode",
        type=int,
        help="Mode of operation:\n1 - Create new Archive\n2 - Update Archive\n3 - Export to Spotify",
        default=1,
        required=True
    )

    parser.add_argument(
        "--url",
        type=str,
        nargs="+",
        required=False,
        default=[],
        help="A valid URL to a playlist/s. Separated by space. In quotation marks"
    )

    parser.add_argument(
        "--choices",
        type=str,
        default="11111",
        help="Video parameters selection (channelId, channelTitle, description, videoPublishedAt, thumbnail)"
    )

    parser.add_argument(
        "--ch_id",
        type=str,
        required=False,
        help="A valid YT Chanel ID."
    )

    parser.add_argument(
        "--path",
        type=str,
        help="Full path to a file or save directory.",
        default=os.getcwd()
    )
    
    args = parser.parse_args()
        
    if args.mode == 1:
        if len(args.choices) != len(pM.default_video_params) or not set(args.choices) <= {"0", "1"}:
            parser.error("--choices must contain exactly 5 binary digits (e.g. 10110)")
        choices = dict(zip(
            pM.default_video_params.keys(),
            map(bool, map(int, args.choices))
        ))
        if args.ch_id:
            pM.create_multiple_new_playlist_records_from_channel(args.ch_id, choices)
            pM.save_multiple_playlist_records(os.path.split(args.path)[0], True, True)
            print(f"Archive/s for channel {args.ch_id} created successfully.")
        if args.url:
            for u in args.url:
                pM.create_new_playlist_record(u, choices)
                pM.save_playlist_record(os.path.join(args.path, pM.get_playlist_name(sanitized=True)+".json"), remove_from_list=True)
                print(f"Archive for {u} created successfully.")
    elif args.mode == 2:
        pM.load_playlist_record(args.path)
        n,m,mm = pM.compare_playlist_record_with_online()
        print(f"New elements: {n}\nMissing elements: {m}")
        print(pM.get_playlist_name())
        print(pM.get_playlist_basic_info())
        pM.update_playlist_record(remove_missing=False, add_new=True)
        datetime_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filepath = os.path.splitext(args.path)[0] + f"_updated_{datetime_str}" ".json"
        success = pM.save_playlist_record(filepath, remove_from_list=True)
        print(f"Archive updated successfully: {success}")
    elif args.mode == 3:
        pM.load_playlist_record(args.path)
        print(pM.get_playlist_name())
        print(pM.get_playlist_basic_info())
        added_elements = pM.export_to_spotify()
        print(f"Playlist exported successfully with {added_elements} elements.")
    print("App executed successfully.")

