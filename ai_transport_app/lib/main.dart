import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:fl_chart/fl_chart.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark(),
      home: HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  @override
  _HomePageState createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {

  String station = "Rajiv Chowk";
  String day = "Monday";
  double hour = 9;

  int crowd = 0;
  String suggestion = "";
  List<int> trend = [];

  List<String> stations = [
    "Rajiv Chowk","Kashmere Gate","Central Secretariat","Hauz Khas","AIIMS",
    "Green Park","INA","Lajpat Nagar","Karol Bagh","New Delhi",
    "Chandni Chowk","Noida Sector 18","Botanical Garden","Vaishali",
    "Dwarka Sector 21","Janakpuri West","Rajouri Garden","Dwarka",
    "IGI Airport","Delhi Aerocity"
  ];

  List<String> days = [
    "Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"
  ];

  Future<void> predictCrowd() async {
    final url = Uri.parse(
        "http://10.0.2.2:8000/predict?station=$station&hour=${hour.toInt()}&day=$day"
    );

    final response = await http.get(url);
    final data = jsonDecode(response.body);

    setState(() {
      crowd = data["crowd"] ?? 0;
      suggestion = data["suggestion"] ?? "";
      trend = data["trend"] != null ? List<int>.from(data["trend"]) : [];
    });
  }

  Color getColor() {
    if (crowd > 200000) return Colors.red;
    if (crowd > 100000) return Colors.orange;
    return Colors.green;
  }

  // 🔥 REAL GRAPH
  Widget buildGraph() {
    if (trend.isEmpty) return Text("No Data");

    return SizedBox(
      height: 200,
      child: LineChart(
        LineChartData(
          borderData: FlBorderData(show: false),
          gridData: FlGridData(show: false),
          titlesData: FlTitlesData(show: false),
          lineBarsData: [
            LineChartBarData(
              spots: trend.asMap().entries.map((e) {
                return FlSpot(e.key.toDouble(), e.value.toDouble());
              }).toList(),
              isCurved: true,
              dotData: FlDotData(show: true),
            )
          ],
        ),
      ),
    );
  }

  // 🔍 SEARCHABLE DROPDOWN
  Widget stationSearch() {
    return Autocomplete<String>(
      initialValue: TextEditingValue(text: station),
      optionsBuilder: (TextEditingValue textEditingValue) {
        return stations.where((s) =>
            s.toLowerCase().contains(textEditingValue.text.toLowerCase()));
      },
      onSelected: (value) {
        setState(() {
          station = value;
        });
      },
    );
  }

  Widget card(String title, Widget child) {
    return Container(
      margin: EdgeInsets.symmetric(vertical: 10),
      padding: EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.grey[900],
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: [
          Text(title),
          child
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("🚇 AI Transport System")),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(16),
        child: Column(
          children: [

            card("🔍 Search Station", stationSearch()),

            card("📅 Day",
              DropdownButton<String>(
                value: day,
                isExpanded: true,
                items: days.map((d) =>
                    DropdownMenuItem(value: d, child: Text(d))).toList(),
                onChanged: (v) => setState(() => day = v!),
              )
            ),

            card("⏰ Hour: ${hour.toInt()}",
              Slider(
                value: hour,
                min: 0,
                max: 23,
                onChanged: (v) => setState(() => hour = v),
              )
            ),

            ElevatedButton(
              onPressed: predictCrowd,
              child: Text("🚀 Predict"),
            ),

            SizedBox(height: 20),

            Text("Crowd: $crowd", style: TextStyle(fontSize: 22)),
            Text(suggestion, style: TextStyle(color: getColor())),

            SizedBox(height: 20),

            Text("📊 Trend"),
            buildGraph(),
          ],
        ),
      ),
    );
  }
}