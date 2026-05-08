<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>findLargestAirlines</title>
</head>
<body>
    <h2>findLargestAirlines</h2>

    <form method="post" action="/findLargestAirlines">
        N: <input type="number" name="n" required><br><br>
        <input type="submit" value="Εκτέλεση">
    </form>

    % if error:
        <p style="color:red;">{{error}}</p>
    % end

    % if result:
        <table border="1">
            <tr>
                <th>Όνομα</th>
                <th>Κωδικός</th>
                <th>Πλήθος Αεροσκαφών</th>
                <th>Πλήθος Πτήσεων</th>
            </tr>
            % for row in result:
            <tr>
                <td>{{row['name']}}</td>
                <td>{{row['code']}}</td>
                <td>{{row['airplanes_count']}}</td>
                <td>{{row['flights_count']}}</td>
            </tr>
            % end
        </table>
    % end

    <br><a href="/">Αρχική</a>
</body>
</html>