<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>findAirportVisitors</title>
</head>
<body>
    <h2>findAirportVisitors</h2>

    <form method="post" action="/findAirportVisitors">
        Όνομα εταιρείας: <input type="text" name="airline_name" required><br><br>
        Από ημερομηνία: <input type="date" name="date_a" required><br><br>
        Έως ημερομηνία: <input type="date" name="date_b" required><br><br>
        <input type="submit" value="Εκτέλεση">
    </form>

    % if error:
        <p style="color:red;">{{error}}</p>
    % end

    % if result:
        <table border="1">
            <tr>
                <th>Αεροδρόμιο</th>
                <th>Συνολικοί Επισκέπτες</th>
            </tr>
            % for row in result:
            <tr>
                <td>{{row['airport_name']}}</td>
                <td>{{row['visitors_count']}}</td>
            </tr>
            % end
        </table>
    % end

    <br><a href="/">Αρχική</a>
</body>
</html>