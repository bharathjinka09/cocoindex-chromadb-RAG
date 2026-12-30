import time
import cocoindex
from index_docs import docs_to_chromadb


def main():
    cocoindex.init()
    cocoindex.setup_all_flows()

    stats = docs_to_chromadb.update()
    print("Initial sync:", stats)

    while True:
        time.sleep(10)
        delta_stats = docs_to_chromadb.update()
        print("Delta sync:", delta_stats)


if __name__ == "__main__":
    main()
