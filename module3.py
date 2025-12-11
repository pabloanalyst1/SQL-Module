"""

Ok, so, this program connects to a MySQL database (videogames_db),
builds SQL commands in Python, submits them to the database,
receives the results, and uses them in simple console output.
"""

import mysql.connector
from mysql.connector import Error


def get_connection():
    """
    Opens and returns a new connection to the MySQL database.

    """
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root1234",
        database="videogames_db"
    )


def print_header(title: str) -> None:
    """
    Prints a formatted header to separate different sections
    in the console output.
    """
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def show_total_games() -> None:
    """
    Retrieves and prints the total number of games stored
    in the videogames table.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM videogames")
    total = cursor.fetchone()[0]

    print_header("Total number of games in the database")
    print(f"Total games: {total}")

    cursor.close()
    conn.close()


def show_top_games(limit: int = 10) -> None:
    """
    Retrieves and prints the top N games ordered by global sales.
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT id, name, platform, year, global_sales
        FROM videogames
        ORDER BY global_sales DESC
        LIMIT %s
    """
    cursor.execute(query, (limit,))
    rows = cursor.fetchall()

    print_header(f"Top {limit} games by global sales")
    for row in rows:
        game_id, name, platform, year, sales = row
        print(f"[{game_id}] {name} ({platform}, {year}) - {sales} M")

    cursor.close()
    conn.close()


def show_sales_by_genre() -> None:
    """
    Uses an aggregate function (SUM) to summarize global sales
    grouped by genre.
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT genre, SUM(global_sales) AS total_sales
        FROM videogames
        GROUP BY genre
        ORDER BY total_sales DESC
    """
    cursor.execute(query)
    rows = cursor.fetchall()

    print_header("Total global sales by genre (SUM)")
    for genre, total_sales in rows:
        print(f"{genre:<15} {total_sales:>8.2f} M")

    cursor.close()
    conn.close()


def show_average_sales() -> None:
    """
    Uses an aggregate function (AVG) to calculate the
    average global sales across all games.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT AVG(global_sales) FROM videogames")
    avg_sales = cursor.fetchone()[0]

    print_header("Average global sales for all games (AVG)")
    print(f"Average global sales: {avg_sales:.2f} M")

    cursor.close()
    conn.close()


def insert_new_game(
    name: str,
    genre: str,
    platform: str,
    publisher: str,
    year: int,
    global_sales: float
) -> None:
    """
    Inserts a new game into the videogames table.

    The function calculates the next id value using MAX(id) + 1
    to keep the primary key unique.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Get next available id
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM videogames")
    next_id = cursor.fetchone()[0]

    insert_query = """
        INSERT INTO videogames (id, name, genre, platform, publisher, year, global_sales)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(
        insert_query,
        (next_id, name, genre, platform, publisher, year, global_sales)
    )
    conn.commit()

    print_header("Insert new game")
    print(f"Inserted game with id={next_id}: {name}")

    cursor.close()
    conn.close()


def update_game_sales(game_id: int, new_sales: float) -> None:
    """
    Updates the global_sales value for a specific game id.
    Demonstrates the MODIFY (UPDATE) operation.
    """
    conn = get_connection()
    cursor = conn.cursor()

    update_query = """
        UPDATE videogames
        SET global_sales = %s
        WHERE id = %s
    """
    cursor.execute(update_query, (new_sales, game_id))
    conn.commit()

    print_header("Update game sales")
    print(f"Updated game id={game_id} to global_sales={new_sales} M")

    cursor.close()
    conn.close()


def delete_game(game_id: int) -> None:
    """
    Deletes a single game by id from the database.
    Demonstrates the DELETE operation.
    """
    conn = get_connection()
    cursor = conn.cursor()

    delete_query = "DELETE FROM videogames WHERE id = %s"
    cursor.execute(delete_query, (game_id,))
    conn.commit()

    print_header("Delete game")
    print(f"Deleted game with id={game_id}")

    cursor.close()
    conn.close()


def show_games_after_year(min_year: int) -> None:
    """
    Retrieves and prints all games released after the given year.
    Demonstrates filtering using a numeric/year column.
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT id, name, platform, year, global_sales
        FROM videogames
        WHERE year > %s
        ORDER BY year ASC, name ASC
    """
    cursor.execute(query, (min_year,))
    rows = cursor.fetchall()

    print_header(f"Games released after {min_year}")
    for row in rows:
        game_id, name, platform, year, sales = row
        print(f"[{game_id}] {name} ({platform}, {year}) - {sales} M")

    cursor.close()
    conn.close()


def main_menu() -> None:
    """
    Simple text menu that allows the user to choose different
    database operations. This demonstrates that the program
    not only sends SQL to the database but also uses the
    results in a meaningful way in the UI.
    """
    while True:
        print_header("Video Games Database Demo - Main Menu")
        print("1. Show total number of games")
        print("2. Show top 10 games by global sales")
        print("3. Show sales summary by genre (SUM)")
        print("4. Show average global sales (AVG)")
        print("5. Insert a new game")
        print("6. Update game sales")
        print("7. Delete a game")
        print("8. Show games released after a specific year")
        print("9. Exit")
        choice = input("Choose an option (1-9): ").strip()

        if choice == "1":
            show_total_games()
        elif choice == "2":
            show_top_games(10)
        elif choice == "3":
            show_sales_by_genre()
        elif choice == "4":
            show_average_sales()
        elif choice == "5":
            # Simple hard-coded insert for demo purposes
            insert_new_game(
                name="New Demo Game",
                genre="Adventure",
                platform="PC",
                publisher="Demo Studio",
                year=2025,
                global_sales=1.25
            )
        elif choice == "6":
            game_id = int(input("Enter game id to update: "))
            new_sales = float(input("Enter new global sales value: "))
            update_game_sales(game_id, new_sales)
        elif choice == "7":
            game_id = int(input("Enter game id to delete: "))
            delete_game(game_id)
        elif choice == "8":
            min_year = int(input("Show games after year: "))
            show_games_after_year(min_year)
        elif choice == "9":
            print("Exiting program...")
            break
        else:
            print("Invalid option. Please choose between 1 and 9.")


if __name__ == "__main__":
    main_menu()
