<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>findAlternativeFlights</title>
</head>
<body>
    <h2>findAlternativeFlights</h2>

    <form method="post" action="/findAlternativeFlights">
        Πόλη αφετηρίας: <input type="text" name="city_a" required><br><br>
        Πόλη προορισμού: <input type="text" name="city_b" required><br><br>
        Ημερομηνία: <input type="date" name="flight_date" required><br><br>
        <input type="submit" value="Εκτέλεση">
    </form>

    % if error:
        <p style="color:red;">{{error}}</p>
    % end

    % if result:
        <table border="1">
            <tr>
                <th>Flight ID</th>
                <th>Alias Εταιρείας</th>
                <th>Αεροδρόμιο Προορισμού</th>
                <th>Μοντέλο Αεροσκάφους</th>
            </tr>
            % for row in result:
            <tr>
                <td>{{row['flight_id']}}</td>
                <td>{{row['airline_alias']}}</td>
                <td>{{row['destination_airport']}}</td>
                <td>{{row['airplane_model']}}</td>
            </tr>
            % end
        </table>
    % end

    <br><a href="/">Αρχική</a>
</body>
</html>