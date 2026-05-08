<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>findAirlinebyAge</title>
</head>
<body>
    <h2>findAirlinebyAge</h2>

    <form method="post" action="/findAirlinebyAge">
        X: <input type="number" name="x" required><br><br>
        Y: <input type="number" name="y" required><br><br>
        <input type="submit" value="Εκτέλεση">
    </form>

    % if error:
        <p style="color:red;">{{error}}</p>
    % end

    % if result:
        <table border="1">
            <tr>
                <th>Αεροπορική Εταιρεία</th>
                <th>Πλήθος Ταξιδιωτών</th>
                <th>Πλήθος Αεροσκαφών</th>
            </tr>
            % for row in result:
            <tr>
                <td>{{row['name']}}</td>
                <td>{{row['travellers_count']}}</td>
                <td>{{row['airplanes_count']}}</td>
            </tr>
            % end
        </table>
    % end

    <br><a href="/">Αρχική</a>
</body>
</html>