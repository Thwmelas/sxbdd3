<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>updatePassengerStatus</title>
</head>
<body>
    <h2>updatePassengerStatus</h2>

    <form method="post" action="/updatePassengerStatus">
        Όνομα εταιρείας: <input type="text" name="airline_name" required><br><br>

        Tier:
        <select name="tier">
            <option value="Basic">Basic</option>
            <option value="Silver">Silver</option>
            <option value="Gold">Gold</option>
            <option value="Platinum">Platinum</option>
        </select><br><br>

        <input type="submit" value="Εκτέλεση">
    </form>

    % if error:
        <p style="color:red;">{{error}}</p>
    % end

    % if result:
        <table border="1">
            <tr>
                <th>Όνομα</th>
                <th>Επώνυμο</th>
                <th>Tier</th>
                <th>Πλήθος Πτήσεων</th>
            </tr>
            % for row in result:
            <tr>
                <td>{{row['name']}}</td>
                <td>{{row['surname']}}</td>
                <td>{{row['tier']}}</td>
                <td>{{row['flights_count']}}</td>
            </tr>
            % end
        </table>
    % end

    <br><a href="/">Αρχική</a>
</body>
</html>