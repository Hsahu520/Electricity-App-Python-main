import React, { useState, useEffect } from 'react';
import './App.css';
import { BrowserRouter, Routes, Route, Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { DayPicker } from 'react-day-picker';
import 'react-day-picker/dist/style.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Date Picker Component
const DatePickerInput = ({ name, value, onChange, label, required = false }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [selectedDate, setSelectedDate] = useState(value ? new Date(value) : null);

  const formatDate = (date) => {
    if (!date) return '';
    return date.toISOString().split('T')[0]; // YYYY-MM-DD format
  };

  const handleDateSelect = (date) => {
    if (date) {
      setSelectedDate(date);
      onChange({
        target: {
          name,
          value: formatDate(date)
        }
      });
      setIsOpen(false);
    }
  };

  const displayDate = selectedDate ? selectedDate.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  }) : '';

  return (
    <div className="relative">
      <label className="block text-sm font-medium text-gray-700 mb-2">{label}</label>
      <div className="relative">
        <input
          type="text"
          value={displayDate}
          onClick={() => setIsOpen(!isOpen)}
          readOnly
          required={required}
          placeholder="Click to select date"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 cursor-pointer"
        />
        <div className="absolute right-3 top-2 text-gray-400 pointer-events-none">
          📅
        </div>
      </div>
      
      {isOpen && (
        <div className="absolute top-full left-0 z-50 mt-2 bg-white border border-gray-300 rounded-lg shadow-lg p-4">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700">Select {label}</span>
            <button
              type="button"
              onClick={() => setIsOpen(false)}
              className="text-gray-400 hover:text-gray-600"
            >
              ✕
            </button>
          </div>
          <DayPicker
            mode="single"
            selected={selectedDate}
            onSelect={handleDateSelect}
            className="rdp-custom"
          />
        </div>
      )}
    </div>
  );
};

// Home Page Component
const HomePage = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            🏠 Electricity Billing System
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Manage and calculate electricity bills for all floors with automated meter reading calculations
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {/* Entry Card */}
          <div className="bg-white rounded-2xl shadow-xl p-8 hover:shadow-2xl transition-shadow duration-300">
            <div className="text-center">
              <div className="bg-blue-100 rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl">📊</span>
              </div>
              <h2 className="text-2xl font-bold text-gray-800 mb-4">Entry Page</h2>
              <p className="text-gray-600 mb-6">
                Enter monthly meter readings for all floors. Initial readings auto-populate from previous entries.
              </p>
              <Link
                to="/entry"
                className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200 inline-block"
              >
                Enter Readings
              </Link>
            </div>
          </div>

          {/* Calculations Card */}
          <div className="bg-white rounded-2xl shadow-xl p-8 hover:shadow-2xl transition-shadow duration-300">
            <div className="text-center">
              <div className="bg-green-100 rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl">🧮</span>
              </div>
              <h2 className="text-2xl font-bold text-gray-800 mb-4">Calculations</h2>
              <p className="text-gray-600 mb-6">
                View calculated bills for each floor and download detailed reports in Excel/Word format.
              </p>
              <Link
                to="/calculations"
                className="bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors duration-200 inline-block"
              >
                View Calculations
              </Link>
            </div>
          </div>
        </div>

        {/* Features Section */}
        <div className="mt-16">
          <h3 className="text-3xl font-bold text-center text-gray-800 mb-8">Key Features</h3>
          <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto">
            <div className="bg-white rounded-xl p-6 shadow-lg">
              <div className="text-2xl mb-3">⚡</div>
              <h4 className="font-semibold text-lg mb-2">Multi-Floor Tracking</h4>
              <p className="text-gray-600">Track electricity consumption for Ground, 1st, 2nd, and 3rd floors separately</p>
            </div>
            <div className="bg-white rounded-xl p-6 shadow-lg">
              <div className="text-2xl mb-3">🔄</div>
              <h4 className="font-semibold text-lg mb-2">Auto-Population</h4>
              <p className="text-gray-600">Previous month's final readings automatically become initial readings</p>
            </div>
            <div className="bg-white rounded-xl p-6 shadow-lg">
              <div className="text-2xl mb-3">📋</div>
              <h4 className="font-semibold text-lg mb-2">Report Generation</h4>
              <p className="text-gray-600">Download detailed billing reports in Excel/Word format</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Entry Page Component
const EntryPage = () => {
  const navigate = useNavigate();
  const [initialValues, setInitialValues] = useState(null);
  const [loading, setLoading] = useState(true);
  const [formData, setFormData] = useState({
    billing_period_start: '',
    billing_period_end: '',
    main_meter_gf_initial: 0,
    main_meter_gf_final: 0,
    sub_meter_ground_initial: 0,
    sub_meter_ground_final: 0,
    main_meter_23_initial: 0,
    main_meter_23_final: 0,
    sub_meter_third_initial: 0,
    sub_meter_third_final: 0,
    per_unit_charge: 6.0,
    water_charges: 200.0
  });

  useEffect(() => {
    fetchInitialValues();
  }, []);

  const fetchInitialValues = async () => {
    try {
      const response = await axios.get(`${API}/readings/latest/initial-values`);
      setInitialValues(response.data);
      setFormData(prev => ({
        ...prev,
        ...response.data
      }));
    } catch (error) {
      console.error('Error fetching initial values:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    let processedValue = value;
    
    if (name.includes('charge')) {
      processedValue = parseFloat(value) || 0;
    } else if (name.includes('period')) {
      processedValue = value; // Keep date strings as strings
    } else {
      processedValue = parseInt(value) || 0;
    }
    
    setFormData(prev => ({
      ...prev,
      [name]: processedValue
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/readings`, formData);
      alert('Meter readings saved successfully!');
      navigate('/calculations');
    } catch (error) {
      console.error('Error saving readings:', error);
      alert('Error saving readings: ' + (error.response?.data?.detail || error.message));
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <div className="text-center mb-8">
              <h1 className="text-3xl font-bold text-gray-800 mb-2">📊 Enter Meter Readings</h1>
              <p className="text-gray-600">Enter the monthly electricity meter readings for all floors</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-8">
              {/* Billing Period */}
              <div className="bg-blue-50 rounded-xl p-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">Billing Period</h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <DatePickerInput
                    name="billing_period_start"
                    value={formData.billing_period_start}
                    onChange={handleInputChange}
                    label="Start Date"
                    required={true}
                  />
                  <DatePickerInput
                    name="billing_period_end"
                    value={formData.billing_period_end}
                    onChange={handleInputChange}
                    label="End Date"
                    required={true}
                  />
                </div>
              </div>

              {/* Ground + First Floor Meters */}
              <div className="bg-green-50 rounded-xl p-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">🏠 Ground + First Floor Meters</h3>
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Main Meter Initial Reading</label>
                      <input
                        type="number"
                        name="main_meter_gf_initial"
                        value={formData.main_meter_gf_initial}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Sub Meter Ground Initial</label>
                      <input
                        type="number"
                        name="sub_meter_ground_initial"
                        value={formData.sub_meter_ground_initial}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Main Meter Final Reading</label>
                      <input
                        type="number"
                        name="main_meter_gf_final"
                        value={formData.main_meter_gf_final}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Sub Meter Ground Final</label>
                      <input
                        type="number"
                        name="sub_meter_ground_final"
                        value={formData.sub_meter_ground_final}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* 2nd + 3rd Floor Meters */}
              <div className="bg-purple-50 rounded-xl p-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">🏢 2nd + 3rd Floor Meters</h3>
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Main Meter Initial Reading</label>
                      <input
                        type="number"
                        name="main_meter_23_initial"
                        value={formData.main_meter_23_initial}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Sub Meter 3rd Floor Initial</label>
                      <input
                        type="number"
                        name="sub_meter_third_initial"
                        value={formData.sub_meter_third_initial}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Main Meter Final Reading</label>
                      <input
                        type="number"
                        name="main_meter_23_final"
                        value={formData.main_meter_23_final}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Sub Meter 3rd Floor Final</label>
                      <input
                        type="number"
                        name="sub_meter_third_final"
                        value={formData.sub_meter_third_final}
                        onChange={handleInputChange}
                        required
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  </div>
                </div>
              </div>

              {/* Charges */}
              <div className="bg-yellow-50 rounded-xl p-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">💰 Charges</h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Per Unit Charge (₹)</label>
                    <input
                      type="number"
                      step="0.01"
                      name="per_unit_charge"
                      value={formData.per_unit_charge}
                      onChange={handleInputChange}
                      required
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Water Charges (₹)</label>
                    <input
                      type="number"
                      step="0.01"
                      name="water_charges"
                      value={formData.water_charges}
                      onChange={handleInputChange}
                      required
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </div>

              {/* Submit Button */}
              <div className="text-center">
                <button
                  type="submit"
                  className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-12 rounded-lg transition-colors duration-200 text-lg"
                >
                  💾 Save Readings
                </button>
              </div>
            </form>

            <div className="mt-8 text-center">
              <Link to="/" className="text-blue-600 hover:text-blue-800 font-medium">
                ← Back to Home
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Calculations Page Component
const CalculationsPage = () => {
  const [readings, setReadings] = useState([]);
  const [selectedReading, setSelectedReading] = useState('');
  const [selectedFloor, setSelectedFloor] = useState('all');
  const [calculation, setCalculation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchReadings();
  }, []);

  useEffect(() => {
    if (selectedReading) {
      fetchCalculation();
    }
  }, [selectedReading]);

  const fetchReadings = async () => {
    try {
      const response = await axios.get(`${API}/readings`);
      setReadings(response.data);
      if (response.data.length > 0) {
        setSelectedReading(response.data[0].id);
      }
    } catch (error) {
      console.error('Error fetching readings:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCalculation = async () => {
    if (!selectedReading) return;
    try {
      const response = await axios.get(`${API}/calculations/${selectedReading}`);
      setCalculation(response.data);
    } catch (error) {
      console.error('Error fetching calculation:', error);
    }
  };

  const formatCurrency = (amount) => {
    return `₹${amount.toFixed(2)}`;
  };

  const getFloorData = () => {
    if (!calculation) return null;
    
    const floors = {
      ground: { name: 'Ground Floor', data: calculation.ground_floor, icon: '🏠' },
      first: { name: '1st Floor (Owner)', data: calculation.first_floor, icon: '👑' },
      second: { name: '2nd Floor', data: calculation.second_floor, icon: '🏢' },
      third: { name: '3rd Floor', data: calculation.third_floor, icon: '🔝' }
    };

    if (selectedFloor === 'all') {
      return Object.entries(floors).map(([key, floor]) => ({ ...floor, key }));
    } else {
      return [{ ...floors[selectedFloor], key: selectedFloor }];
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-xl">Loading calculations...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-800 mb-2">🧮 Billing Calculations</h1>
            <p className="text-gray-600">View calculated electricity bills for each floor</p>
          </div>

          {/* Selection Controls */}
          <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Select Billing Period</label>
                <select
                  value={selectedReading}
                  onChange={(e) => setSelectedReading(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                >
                  {readings.map((reading) => (
                    <option key={reading.id} value={reading.id}>
                      {reading.billing_period_start} to {reading.billing_period_end}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Select Floor</label>
                <select
                  value={selectedFloor}
                  onChange={(e) => setSelectedFloor(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                >
                  <option value="all">All Floors</option>
                  <option value="ground">Ground Floor</option>
                  <option value="first">1st Floor (Owner)</option>
                  <option value="second">2nd Floor</option>
                  <option value="third">3rd Floor</option>
                </select>
              </div>
            </div>
          </div>

          {/* Calculation Results */}
          {calculation && (
            <div className="space-y-6">
              {getFloorData().map((floor) => (
                <div key={floor.key} className="bg-white rounded-2xl shadow-lg p-8">
                  <div className="text-center mb-6">
                    <h2 className="text-2xl font-bold text-gray-800 mb-2">
                      {floor.icon} {floor.name}
                    </h2>
                  </div>
                  
                  <div className="grid md:grid-cols-4 gap-6">
                    <div className="text-center p-4 bg-blue-50 rounded-xl">
                      <div className="text-2xl font-bold text-blue-600">{floor.data.units_consumed}</div>
                      <div className="text-sm text-gray-600">Units Consumed</div>
                    </div>
                    <div className="text-center p-4 bg-green-50 rounded-xl">
                      <div className="text-2xl font-bold text-green-600">{formatCurrency(floor.data.electricity_bill)}</div>
                      <div className="text-sm text-gray-600">Electricity Bill</div>
                    </div>
                    <div className="text-center p-4 bg-purple-50 rounded-xl">
                      <div className="text-2xl font-bold text-purple-600">{formatCurrency(floor.data.water_charges)}</div>
                      <div className="text-sm text-gray-600">Water Charges</div>
                    </div>
                    <div className="text-center p-4 bg-red-50 rounded-xl">
                      <div className="text-2xl font-bold text-red-600">{formatCurrency(floor.data.total_amount)}</div>
                      <div className="text-sm text-gray-600">Total Amount</div>
                    </div>
                  </div>
                  
                  <div className="mt-6 p-4 bg-gray-50 rounded-xl">
                    <div className="text-sm text-gray-600">
                      Calculation: {floor.data.units_consumed} units × ₹{floor.data.per_unit_charge} + ₹{floor.data.water_charges} (water) = <strong>{formatCurrency(floor.data.total_amount)}</strong>
                    </div>
                  </div>
                </div>
              ))}

              {/* Summary Card */}
              {selectedFloor === 'all' && (
                <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-2xl shadow-lg p-8">
                  <h3 className="text-2xl font-bold mb-4">📊 Overall Summary</h3>
                  <div className="grid md:grid-cols-3 gap-6">
                    <div className="text-center">
                      <div className="text-3xl font-bold">{formatCurrency(calculation.total_electricity_bill)}</div>
                      <div className="text-sm opacity-90">Total Electricity</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold">{formatCurrency(calculation.total_water_charges)}</div>
                      <div className="text-sm opacity-90">Total Water</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold">{formatCurrency(calculation.grand_total)}</div>
                      <div className="text-sm opacity-90">Grand Total</div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {readings.length === 0 && (
            <div className="text-center py-12">
              <div className="text-gray-500 mb-4">No meter readings found</div>
              <Link
                to="/entry"
                className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-6 rounded-lg transition-colors duration-200"
              >
                Add First Reading
              </Link>
            </div>
          )}

          <div className="mt-8 text-center">
            <Link to="/" className="text-blue-600 hover:text-blue-800 font-medium">
              ← Back to Home
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/entry" element={<EntryPage />} />
          <Route path="/calculations" element={<CalculationsPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
