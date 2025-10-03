import React, { useState, useEffect } from 'react';
import './EmployeeManagement.css';
import { 
  getEmployees, 
  getEmployeeById, 
  createEmployee, 
  updateEmployee, 
  deleteEmployee, 
  getDepartments, 
  getJobs 
} from '../api';
import useAuth from '../hooks/useAuth';

const EmployeeManagement = () => {
  // 🔐 VERIFICACIÓN DE AUTENTICACIÓN
  useAuth();
  
  const [employees, setEmployees] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [allEmployees, setAllEmployees] = useState([]); // 👥 Lista completa para gerentes
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [showDetailModal, setShowDetailModal] = useState(false);
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [editingCell, setEditingCell] = useState(null); // {employeeId, field}
  const [editingValue, setEditingValue] = useState(''); // Valor temporal durante edición
  const [searchTerm, setSearchTerm] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const rowsPerPage = 15;
  const [selectedDepartment, setSelectedDepartment] = useState('');
  const [sortField, setSortField] = useState('apellido');
  const [sortDirection, setSortDirection] = useState('asc');

  // Estado para nuevo empleado
  const [newEmployee, setNewEmployee] = useState({
    primer_nombre: '',
    apellido: '',
    email: '',
    numero_telefono: '',
    fecha_contratacion: '',
    id_trabajo: '',
    salario: '',
    porcentaje_comision: '',
    id_departamento: '',
    id_gerente: ''
  });

  // Cargar datos iniciales (solo una vez)
  useEffect(() => {
    console.log('🚀 Iniciando carga de datos iniciales...');
    fetchDepartments();
    fetchJobs();
    fetchAllEmployeesForManagers(); // 👥 Cargar lista completa para gerentes
  }, []);

  // Recargar empleados cuando cambien los filtros
  useEffect(() => {
    console.log('🔄 Recargando empleados por cambio en filtros...', {
      searchTerm, 
      selectedDepartment, 
      sortField, 
      sortDirection, 
      currentPage
    });
    fetchEmployees();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchTerm, selectedDepartment, sortField, sortDirection, currentPage]);

  // � DEBUG: Monitorear cambios en el formulario
  useEffect(() => {
    console.log('📝 Cambio en formulario detectado:', newEmployee);
    isFormValid(); // Esto llamará el console.log interno
  }, [newEmployee]);

  // �📝 FUNCIÓN AUXILIAR: Validar formulario
  const isFormValid = () => {
    const requiredFields = {
      primer_nombre: newEmployee.primer_nombre.trim(),
      apellido: newEmployee.apellido.trim(), 
      email: newEmployee.email.trim(),
      fecha_contratacion: newEmployee.fecha_contratacion,
      id_trabajo: newEmployee.id_trabajo,
      salario: newEmployee.salario,
      id_departamento: newEmployee.id_departamento
    };
    
    const missingFields = Object.entries(requiredFields)
      .filter(([key, value]) => !value)
      .map(([key]) => key);
    
    if (missingFields.length > 0) {
      console.log('❌ Campos faltantes:', missingFields);
      return false;
    }
    
    console.log('✅ Formulario válido');
    return true;
  };

  const fetchEmployees = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('authToken');
      if (!token) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        setEmployees([]);
        setLoading(false);
        return;
      }

      // 🚀 Usar el servicio centralizado
      const params = {
        search: searchTerm,
        department_id: selectedDepartment,
        sort_field: sortField,
        sort_direction: sortDirection,
        limit: rowsPerPage,
        skip: (currentPage - 1) * rowsPerPage
      };

      const response = await getEmployees(params);

      if (response.status === 401) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        localStorage.removeItem('authToken');
        setEmployees([]);
        setLoading(false);
        return;
      }
      if (response.status >= 500) {
        setError('Error del servidor. Intenta más tarde o contacta al administrador.');
        setEmployees([]);
        setLoading(false);
        return;
      }
      if (!response.ok) {
        const errorText = await response.text();
        setError(`Error ${response.status}: ${errorText}`);
        setEmployees([]);
        setLoading(false);
        return;
      }
      const data = await response.json();
      
      // 🐛 DEBUG: Verificar qué datos estamos recibiendo
      console.log('📊 Datos recibidos del backend:', data);
      console.log('� Estructura completa de data:', JSON.stringify(data, null, 2));
      console.log('�👥 Empleados extraídos con data.items:', data.items || []);
      console.log('👥 Empleados extraídos directo:', data);
      console.log('📈 Total empleados:', data.total);
      console.log('🔑 Claves del objeto:', Object.keys(data));
      
      // ✅ Corregir acceso a los datos - el backend devuelve data.data
      const employeesData = data.data || data; // Fallback por si cambia la estructura
      
      setEmployees(employeesData.items || []);
      console.log('✅ Empleados guardados en estado:', employeesData.items || []);
      // Actualizar total páginas si existe en la respuesta
      if (employeesData.total) {
        setTotalPages(Math.ceil(employeesData.total / rowsPerPage));
      } else {
        setTotalPages(1);
      }
      setError(null);
    } catch (error) {
      console.error('Error fetching employees:', error);
      setError(`Error al cargar empleados: ${error.message}`);
      setEmployees([]);
    } finally {
      setLoading(false);
    }
  };

  const fetchDepartments = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (!token) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        setDepartments([]);
        return;
      }

      // 🚀 Usar el servicio centralizado
      const response = await getDepartments();

      if (response.status === 401) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        setDepartments([]);
        return;
      }
      if (response.status >= 500) {
        setError('Error del servidor al cargar departamentos.');
        setDepartments([]);
        return;
      }
      if (!response.ok) {
        const errorText = await response.text();
        setError(`Error ${response.status}: ${errorText}`);
        setDepartments([]);
        return;
      }
      const departments = await response.json();
      
      // 🐛 DEBUG: Verificar departamentos
      console.log('🏢 Departamentos recibidos:', departments);
      
      setDepartments(departments);
      setError(null);
    } catch (err) {
      console.error('Error al cargar departamentos:', err);
      setError('Error al cargar departamentos.');
      setDepartments([]);
    }
  };

  const fetchJobs = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (!token) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        setJobs([]);
        return;
      }
      // 🚀 Usar el servicio centralizado
      const response = await getJobs();
      if (response.status === 401) {
        setError('Sesión expirada. Por favor, inicia sesión nuevamente.');
        setJobs([]);
        return;
      }
      if (response.status >= 500) {
        setError('Error del servidor al cargar trabajos.');
        setJobs([]);
        return;
      }
      if (!response.ok) {
        const errorText = await response.text();
        setError(`Error ${response.status}: ${errorText}`);
        setJobs([]);
        return;
      }
      const jobs = await response.json();
      
      // 🐛 DEBUG: Verificar trabajos
      console.log('💼 Trabajos recibidos:', jobs);
      
      setJobs(jobs);
      setError(null);
    } catch (err) {
      console.error('Error al cargar trabajos:', err);
      setError('Error al cargar trabajos.');
      setJobs([]);
    }
  };

  // 👥 Función para obtener TODOS los empleados (para lista de gerentes)
  const fetchAllEmployeesForManagers = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (!token) return;

      // 🚀 Obtener TODOS los empleados sin filtros ni paginación
      const params = {
        limit: 100,  // Máximo permitido por el backend
        skip: 0
      };

      console.log('🔍 Solicitando empleados para gerentes con params:', params);
      const response = await getEmployees(params);
      console.log('📡 Respuesta recibida:', response.status, response.ok);
      
      if (response.ok) {
        const data = await response.json();
        const employeesData = data.data || data;
        
        console.log('👥 Empleados para gerentes:', employeesData.items?.length || 0);
        console.log('📋 Lista completa de empleados:', employeesData.items);
        setAllEmployees(employeesData.items || []);
      } else {
        console.error('❌ Error al obtener empleados para gerentes:', response.status, await response.text());
      }
    } catch (err) {
      console.error('Error cargando empleados para gerentes:', err);
    }
  };

  // ✏️ FUNCIONES PARA EDICIÓN DIRECTA EN TABLA (Ya implementadas más abajo)

  // Ya no se filtra ni ordena en frontend, solo mostrar employees
  const filteredEmployees = employees;
  
  // 🐛 DEBUG: Verificar estado de employees
  console.log('🔍 Estado actual de employees:', employees);
  console.log('📊 Empleados filtrados para mostrar:', filteredEmployees);

  // Manejo del doble click para editar
  const handleCellDoubleClick = (employeeId, field, value) => {
    if (field === 'nombre_departamento' || field === 'titulo_trabajo' || field === 'nombre_gerente') {
      return; // No permitir editar campos calculados
    }
    
    setEditingCell({
      employeeId,
      field,
      value: value || ''
    });
  };

  // Manejo de cambio en celda editada
  const handleCellChange = (e) => {
    setEditingCell({
      ...editingCell,
      value: e.target.value
    });
  };

  // Manejo de teclas en edición
  const handleCellKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleCellBlur();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      setEditingCell(null);
    }
  };

  // Confirmar edición de celda
  const handleCellBlur = async () => {
    if (!editingCell) return;

    console.log('💾 Guardando edición de celda:', editingCell);

    try {
      // Encontrar empleado actual
      const currentEmployee = employees.find(emp => emp.id_empleado === editingCell.employeeId);
      if (!currentEmployee) {
        console.error('❌ Empleado no encontrado');
        setEditingCell(null);
        return;
      }

      // Procesar valor según el tipo de campo
      let processedValue = editingCell.value;
      if (editingCell.field === 'salario' || editingCell.field === 'porcentaje_comision') {
        processedValue = parseFloat(editingCell.value) || 0;
      }

      // Preparar datos completos para actualización
      const updatedData = {
        ...currentEmployee,
        [editingCell.field]: processedValue
      };

      console.log('📤 Enviando actualización:', updatedData);

      // 🚀 Llamar al API para actualizar en la base de datos
      const response = await updateEmployee(editingCell.employeeId, updatedData);
      
      if (response.ok) {
        const result = await response.json();
        console.log('✅ Actualización exitosa:', result);

        // Actualizar estado local
        const updatedEmployees = employees.map(emp => {
          if (emp.id_empleado === editingCell.employeeId) {
            return {
              ...emp,
              [editingCell.field]: processedValue
            };
          }
          return emp;
        });

        setEmployees(updatedEmployees);
        setError(null);
        
      } else {
        const errorText = await response.text();
        console.error('❌ Error en actualización:', errorText);
        setError(`Error al actualizar: ${errorText}`);
      }
      
    } catch (err) {
      console.error('❌ Error al actualizar empleado:', err);
      setError('Error al guardar los cambios');
    }

    setEditingCell(null);
  };

  // Manejo del modal para nuevo empleado o edición
  const handleSaveEmployee = async () => {
    try {
      const token = localStorage.getItem('authToken');
      if (!token) {
        setError('No se encontró token de autenticación');
        return;
      }

      // Preparar datos para enviar
      const employeeData = {
        primer_nombre: newEmployee.primer_nombre,
        apellido: newEmployee.apellido,
        email: newEmployee.email,
        numero_telefono: newEmployee.numero_telefono || null,
        fecha_contratacion: newEmployee.fecha_contratacion,
        id_trabajo: newEmployee.id_trabajo,
        salario: parseFloat(newEmployee.salario),
        porcentaje_comision: newEmployee.porcentaje_comision ? parseFloat(newEmployee.porcentaje_comision) : null,
        id_departamento: parseInt(newEmployee.id_departamento),
        id_gerente: newEmployee.id_gerente ? parseInt(newEmployee.id_gerente) : null
      };
      
      console.log('📤 Datos a enviar al backend:', employeeData);

      let response;
      
      if (selectedEmployee) {
        // 🚀 Editando empleado existente - usar servicio centralizado
        response = await updateEmployee(selectedEmployee.id_empleado, employeeData);
      } else {
        // 🚀 Creando nuevo empleado - usar servicio centralizado
        response = await createEmployee(employeeData);
      }

      if (!response.ok) {
        throw new Error(`Error ${response.status}: ${response.statusText}`);
      }

      // 🎉 Procesar respuesta exitosa
      const result = await response.json();
      console.log('✅ Respuesta de creación/edición:', result);
      
      // Mostrar mensaje de éxito
      if (result.status === 'success') {
        setError(null); // Limpiar errores previos
        alert(result.message || (selectedEmployee ? 'Empleado actualizado exitosamente' : 'Empleado creado exitosamente'));
      }

      // Recargar la lista de empleados
      await fetchEmployees();
      
      // Resetear formulario
      setNewEmployee({
        primer_nombre: '',
        apellido: '',
        email: '',
        numero_telefono: '',
        fecha_contratacion: '',
        id_trabajo: '',
        salario: '',
        porcentaje_comision: '',
        id_departamento: '',
        id_gerente: ''
      });
      
      setSelectedEmployee(null);
      setShowModal(false);
      
    } catch (error) {
      console.error('Error saving employee:', error);
      setError(`Error al guardar empleado: ${error.message}`);
      
      // Fallback: actualizar localmente
      try {
        const department = departments.find(d => d.id_departamento.toString() === newEmployee.id_departamento);
        const job = jobs.find(j => j.id_trabajo === newEmployee.id_trabajo);
        const manager = allEmployees.find(e => e.id_empleado.toString() === newEmployee.id_gerente);
        
        const employeeDataFallback = {
          ...newEmployee,
          nombre_departamento: department?.nombre_departamento || '',
          titulo_trabajo: job?.titulo_trabajo || '',
          nombre_gerente: manager ? `${manager.primer_nombre} ${manager.apellido}` : null,
          salario: parseFloat(newEmployee.salario),
          porcentaje_comision: newEmployee.porcentaje_comision ? parseFloat(newEmployee.porcentaje_comision) : null,
          id_departamento: parseInt(newEmployee.id_departamento),
          id_gerente: newEmployee.id_gerente ? parseInt(newEmployee.id_gerente) : null
        };

        if (selectedEmployee) {
          // Editando empleado existente
          const updatedEmployees = employees.map(emp => {
            if (emp.id_empleado === selectedEmployee.id_empleado) {
              return { ...employeeDataFallback, id_empleado: selectedEmployee.id_empleado };
            }
            return emp;
          });
          setEmployees(updatedEmployees);
        } else {
          // Agregando nuevo empleado
          const newId = Math.max(...employees.map(e => e.id_empleado)) + 1;
          const newEmployeeData = { ...employeeDataFallback, id_empleado: newId };
          setEmployees([...employees, newEmployeeData]);
        }
        
        // Resetear formulario
        setNewEmployee({
          primer_nombre: '',
          apellido: '',
          email: '',
          numero_telefono: '',
          fecha_contratacion: '',
          id_trabajo: '',
          salario: '',
          porcentaje_comision: '',
          id_departamento: '',
          id_gerente: ''
        });
        
        setSelectedEmployee(null);
        setShowModal(false);
      } catch (fallbackError) {
        console.error('Error in fallback save:', fallbackError);
      }
    }
  };

  // Manejo de ordenamiento
  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('asc');
    }
  };

  // Manejo de acciones de empleados
  const handleViewEmployee = async (employee) => {
    try {
      console.log('👁️ Abriendo detalles para empleado:', employee.primer_nombre, employee.apellido);
      
      // 🚨 Si allEmployees está vacío, cargar empleados completos
      if (allEmployees.length === 0) {
        console.log('⚠️ allEmployees está vacío, cargando empleados...');
        await fetchAllEmployeesForManagers();
      }
      
      const token = localStorage.getItem('authToken');
      if (!token) {
        setError('No se encontró token de autenticación');
        return;
      }

      // 🚀 Usar servicio centralizado
      const response = await getEmployeeById(employee.id_empleado);

      if (!response.ok) {
        throw new Error(`Error ${response.status}: ${response.statusText}`);
      }

      const employeeDetails = await response.json();
      console.log('📊 Datos del empleado individual recibidos:', employeeDetails);
      console.log('🔍 ID gerente en respuesta individual:', employeeDetails.id_gerente);
      setSelectedEmployee(employeeDetails);
      setShowDetailModal(true);
      
    } catch (error) {
      console.error('Error loading employee details:', error);
      // Fallback a datos básicos
      setSelectedEmployee(employee);
      setShowDetailModal(true);
    }
  };

  const handleEditEmployee = async (employee) => {
    console.log('✏️ Editando empleado:', employee.primer_nombre, employee.apellido);
    
    // 🚨 Si allEmployees está vacío, cargar empleados completos
    if (allEmployees.length === 0) {
      console.log('⚠️ allEmployees está vacío para edición, cargando empleados...');
      await fetchAllEmployeesForManagers();
    }
    
    // Llenar el formulario con los datos del empleado para edición
    setNewEmployee({
      primer_nombre: employee.primer_nombre,
      apellido: employee.apellido,
      email: employee.email,
      numero_telefono: employee.numero_telefono,
      fecha_contratacion: employee.fecha_contratacion,
      id_trabajo: employee.id_trabajo,
      salario: employee.salario.toString(),
      porcentaje_comision: employee.porcentaje_comision ? employee.porcentaje_comision.toString() : '',
      id_departamento: employee.id_departamento.toString(),
      id_gerente: employee.id_gerente ? employee.id_gerente.toString() : ''
    });
    setSelectedEmployee(employee); // Para saber que estamos editando
    setShowModal(true);
  };

  const handleDeleteEmployee = async (employee) => {
    if (window.confirm(`¿Estás seguro de que deseas eliminar a ${employee.primer_nombre} ${employee.apellido}?`)) {
      try {
        const token = localStorage.getItem('authToken');
        if (!token) {
          setError('No se encontró token de autenticación');
          return;
        }

        // 🚀 Usar servicio centralizado
        const response = await deleteEmployee(employee.id_empleado);

        if (!response.ok) {
          throw new Error(`Error ${response.status}: ${response.statusText}`);
        }

        // Recargar la lista de empleados
        await fetchEmployees();
        
      } catch (error) {
        console.error('Error deleting employee:', error);
        setError(`Error al eliminar empleado: ${error.message}`);
        // Fallback: eliminar localmente
        const updatedEmployees = employees.filter(emp => emp.id_empleado !== employee.id_empleado);
        setEmployees(updatedEmployees);
      }
    }
  };

  // Obtener detalles completos del empleado con relaciones
  const getEmployeeDetails = (employee) => {
    console.log('🔍 Obteniendo detalles para empleado:', employee.id_empleado, employee.primer_nombre);
    console.log('👥 allEmployees disponibles:', allEmployees.length);
    console.log('🔍 Buscando gerente con ID:', employee.id_gerente);
    
    const department = departments.find(d => d.id_departamento === employee.id_departamento);
    const job = jobs.find(j => j.id_trabajo === employee.id_trabajo);
    const manager = allEmployees.find(e => e.id_empleado === employee.id_gerente);
    const subordinates = allEmployees.filter(e => e.id_gerente === employee.id_empleado);
    
    console.log('👤 Gerente encontrado:', manager ? `${manager.primer_nombre} ${manager.apellido}` : 'No encontrado');
    console.log('👥 Subordinados encontrados:', subordinates.length);
    
    // Calcular estadísticas
    const yearsWorking = Math.floor((new Date() - new Date(employee.fecha_contratacion)) / (365.25 * 24 * 60 * 60 * 1000));
    const totalCompensation = employee.salario + (employee.porcentaje_comision ? employee.salario * employee.porcentaje_comision : 0);
    
    return {
      ...employee,
      department,
      job,
      manager,
      subordinates,
      yearsWorking,
      totalCompensation
    };
  };

  const [totalPages, setTotalPages] = useState(1);

  const handlePageChange = (page) => {
    if (page >= 1 && page <= totalPages) {
      setCurrentPage(page);
    }
  };

  // Buscar solo al presionar Enter
  const handleSearchInputChange = (e) => {
    setSearchInput(e.target.value);
  };
  const handleSearchInputKeyDown = (e) => {
    if (e.key === 'Enter') {
      setSearchTerm(searchInput);
      setCurrentPage(1);
    }
  };

  // Si cambia el filtro de departamento, reiniciar página y buscar
  useEffect(() => {
    setCurrentPage(1);
  }, [searchTerm, selectedDepartment, sortField, sortDirection]);

  // ✅ useEffect duplicado eliminado - ya existe arriba

  if (loading) {
    return (
      <div className="employee-management">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>Cargando empleados...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="employee-management">
        <div className="error-message">
          <span className="error-icon">⚠️</span>
          <p>{error}</p>
          <button onClick={fetchEmployees} className="retry-btn">Reintentar</button>
        </div>
      </div>
    );
  }

  return (
    <div className="employee-management">
      {/* Header */}
      <div className="employee-header">
        <div className="header-title">
          <h2>Gestión de Empleados</h2>
          <p>Administra la información de los empleados con edición en línea</p>
        </div>
        <button 
          className="add-employee-btn"
          onClick={() => setShowModal(true)}
        >
          <span className="btn-icon">👤</span>
          Agregar Empleado
        </button>
      </div>

      {/* Filtros */}
      <div className="filters-section">
        <div className="search-box">
          <span className="search-icon">🔍</span>
          <input
            type="text"
            placeholder="Buscar por nombre, email o trabajo..."
            value={searchInput}
            onChange={handleSearchInputChange}
            onKeyDown={handleSearchInputKeyDown}
          />
        </div>
        <select
          value={selectedDepartment}
          onChange={(e) => setSelectedDepartment(e.target.value)}
          className="department-filter"
        >
          <option value="">Todos los Departamentos</option>
          {departments.map(dept => (
            <option key={dept.id_departamento} value={dept.id_departamento}>
              {dept.nombre_departamento}
            </option>
          ))}
        </select>
        <div className="results-info">
          Página {currentPage} de {totalPages}
        </div>
      </div>

      {/* Tabla de empleados */}
      <div className="table-container">
        <table className="employees-table">
          <thead>
            <tr>
              <th onClick={() => handleSort('id_empleado')} className="sortable">
                ID {sortField === 'id_empleado' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th onClick={() => handleSort('primer_nombre')} className="sortable">
                Nombre {sortField === 'primer_nombre' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th onClick={() => handleSort('apellido')} className="sortable">
                Apellido {sortField === 'apellido' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th onClick={() => handleSort('email')} className="sortable">
                Email {sortField === 'email' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th>Teléfono</th>
              <th onClick={() => handleSort('fecha_contratacion')} className="sortable">
                Fecha Contratación {sortField === 'fecha_contratacion' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th>Trabajo</th>
              <th onClick={() => handleSort('salario')} className="sortable">
                Salario {sortField === 'salario' && (sortDirection === 'asc' ? '↑' : '↓')}
              </th>
              <th>Comisión %</th>
              <th>Departamento</th>
              <th>Gerente</th>
              <th className="actions-header">Acciones</th>
            </tr>
          </thead>
          <tbody>
            {/* 🐛 DEBUG: Mostrar cantidad de empleados */}
            {console.log('🎯 Renderizando tabla con empleados:', filteredEmployees.length, filteredEmployees)}
            {filteredEmployees.length === 0 && (
              <tr>
                <td colSpan="12" style={{textAlign: 'center', padding: '20px'}}>
                  {loading ? '⏳ Cargando empleados...' : '📭 No hay empleados para mostrar'}
                </td>
              </tr>
            )}
            {filteredEmployees.map(employee => (
              <tr key={employee.id_empleado}>
                <td className="employee-id">{employee.id_empleado}</td>
                
                <td
                  className="editable-cell"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'primer_nombre', employee.primer_nombre)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'primer_nombre' ? (
                    <input
                      type="text"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">{employee.primer_nombre}</span>
                  )}
                </td>

                <td
                  className="editable-cell"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'apellido', employee.apellido)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'apellido' ? (
                    <input
                      type="text"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">{employee.apellido}</span>
                  )}
                </td>

                <td
                  className="editable-cell"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'email', employee.email)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'email' ? (
                    <input
                      type="email"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">{employee.email}</span>
                  )}
                </td>

                <td
                  className="editable-cell"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'numero_telefono', employee.numero_telefono)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'numero_telefono' ? (
                    <input
                      type="text"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">{employee.numero_telefono}</span>
                  )}
                </td>

                <td>{new Date(employee.fecha_contratacion).toLocaleDateString()}</td>
                <td className="job-title">{employee.titulo_trabajo}</td>
                
                <td
                  className="editable-cell salary"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'salario', employee.salario)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'salario' ? (
                    <input
                      type="number"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">${employee.salario?.toLocaleString()}</span>
                  )}
                </td>

                <td
                  className="editable-cell"
                  onDoubleClick={() => handleCellDoubleClick(employee.id_empleado, 'porcentaje_comision', employee.porcentaje_comision)}
                >
                  {editingCell?.employeeId === employee.id_empleado && editingCell?.field === 'porcentaje_comision' ? (
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      max="1"
                      value={editingCell.value}
                      onChange={handleCellChange}
                      onBlur={handleCellBlur}
                      onKeyPress={handleCellKeyPress}
                      autoFocus
                      className="cell-input"
                    />
                  ) : (
                    <span title="Doble click para editar">
                      {employee.porcentaje_comision ? `${(employee.porcentaje_comision * 100).toFixed(1)}%` : '-'}
                    </span>
                  )}
                </td>

                <td className="department">{employee.nombre_departamento}</td>
                <td className="manager">{employee.nombre_gerente || 'Sin gerente'}</td>
                
                <td className="actions-cell">
                  <div className="action-buttons">
                    <button
                      className="action-btn view-btn"
                      onClick={() => handleViewEmployee(employee)}
                      title="Ver detalles"
                    >
                      👁️
                    </button>
                    <button
                      className="action-btn edit-btn"
                      onClick={() => handleEditEmployee(employee)}
                      title="Editar empleado"
                    >
                      ✏️
                    </button>
                    <button
                      className="action-btn delete-btn"
                      onClick={() => handleDeleteEmployee(employee)}
                      title="Eliminar empleado"
                    >
                      🗑️
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="table-container">
        <table className="employees-table">
          {/* ...thead y tbody... */}
          {/* ...código existente de la tabla... */}
        </table>
        {/* Paginador mejorado debajo de la tabla */}
        <div className="pagination">
          <button
            className="page-btn first"
            onClick={() => handlePageChange(1)}
            disabled={currentPage === 1}
            title="Primera página"
          >⏮️</button>
          <button
            className="page-btn prev"
            onClick={() => handlePageChange(currentPage - 1)}
            disabled={currentPage === 1}
            title="Anterior"
          >◀️</button>
          {Array.from({ length: totalPages }, (_, i) => i + 1)
            .filter(pageNum =>
              pageNum === 1 ||
              pageNum === totalPages ||
              (pageNum >= currentPage - 2 && pageNum <= currentPage + 2)
            )
            .map((pageNum, idx, arr) => {
              if (idx > 0 && pageNum - arr[idx - 1] > 1) {
                return [
                  <span key={`dots-${pageNum}`} className="page-dots">...</span>,
                  <button
                    key={pageNum}
                    className={`page-btn${currentPage === pageNum ? ' active' : ''}`}
                    onClick={() => handlePageChange(pageNum)}
                    disabled={currentPage === pageNum}
                  >
                    {pageNum}
                  </button>
                ];
              }
              return (
                <button
                  key={pageNum}
                  className={`page-btn${currentPage === pageNum ? ' active' : ''}`}
                  onClick={() => handlePageChange(pageNum)}
                  disabled={currentPage === pageNum}
                >
                  {pageNum}
                </button>
              );
            })}
          <button
            className="page-btn next"
            onClick={() => handlePageChange(currentPage + 1)}
            disabled={currentPage === totalPages}
            title="Siguiente"
          >▶️</button>
          <button
            className="page-btn last"
            onClick={() => handlePageChange(totalPages)}
            disabled={currentPage === totalPages}
            title="Última página"
          >⏭️</button>
        </div>
      </div>

      {/* Modal para agregar/editar empleado */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{selectedEmployee ? 'Editar Empleado' : 'Agregar Nuevo Empleado'}</h3>
              <button className="close-btn" onClick={() => {
                setShowModal(false);
                setSelectedEmployee(null);
                setNewEmployee({
                  primer_nombre: '',
                  apellido: '',
                  email: '',
                  numero_telefono: '',
                  fecha_contratacion: '',
                  id_trabajo: '',
                  salario: '',
                  porcentaje_comision: '',
                  id_departamento: '',
                  id_gerente: ''
                });
              }}>×</button>
            </div>
            
            <div className="modal-body">
              <form className="employee-form">
                <div className="form-row">
                  <div className="form-group">
                    <label>Primer Nombre *</label>
                    <input
                      type="text"
                      value={newEmployee.primer_nombre}
                      onChange={(e) => setNewEmployee({...newEmployee, primer_nombre: e.target.value})}
                      required
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Apellido *</label>
                    <input
                      type="text"
                      value={newEmployee.apellido}
                      onChange={(e) => setNewEmployee({...newEmployee, apellido: e.target.value})}
                      required
                    />
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Email *</label>
                    <input
                      type="email"
                      value={newEmployee.email}
                      onChange={(e) => setNewEmployee({...newEmployee, email: e.target.value})}
                      required
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Teléfono</label>
                    <input
                      type="text"
                      value={newEmployee.numero_telefono}
                      onChange={(e) => setNewEmployee({...newEmployee, numero_telefono: e.target.value})}
                    />
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Fecha de Contratación *</label>
                    <input
                      type="date"
                      value={newEmployee.fecha_contratacion}
                      onChange={(e) => setNewEmployee({...newEmployee, fecha_contratacion: e.target.value})}
                      required
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Trabajo *</label>
                    <select
                      value={newEmployee.id_trabajo}
                      onChange={(e) => setNewEmployee({...newEmployee, id_trabajo: e.target.value})}
                      required
                    >
                      <option value="">Seleccionar trabajo</option>
                      {jobs.map(job => (
                        <option key={job.id_trabajo} value={job.id_trabajo}>
                          {job.titulo_trabajo}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Salario *</label>
                    <input
                      type="number"
                      value={newEmployee.salario}
                      onChange={(e) => setNewEmployee({...newEmployee, salario: e.target.value})}
                      required
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Porcentaje Comisión</label>
                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      max="1"
                      value={newEmployee.porcentaje_comision}
                      onChange={(e) => setNewEmployee({...newEmployee, porcentaje_comision: e.target.value})}
                      placeholder="0.15 (15%)"
                    />
                  </div>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Departamento *</label>
                    <select
                      value={newEmployee.id_departamento}
                      onChange={(e) => setNewEmployee({...newEmployee, id_departamento: e.target.value})}
                      required
                    >
                      <option value="">Seleccionar departamento</option>
                      {departments.map(dept => (
                        <option key={dept.id_departamento} value={dept.id_departamento}>
                          {dept.nombre_departamento}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label>Gerente</label>
                    {console.log('🎯 allEmployees en dropdown:', allEmployees?.length, allEmployees)}
                    <select
                      value={newEmployee.id_gerente}
                      onChange={(e) => setNewEmployee({...newEmployee, id_gerente: e.target.value})}
                    >
                      <option value="">Sin gerente</option>
                      {allEmployees.map(emp => (
                        <option key={emp.id_empleado} value={emp.id_empleado}>
                          {emp.primer_nombre} {emp.apellido}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              </form>
            </div>
            
            <div className="modal-footer">
              <button 
                className="cancel-btn" 
                onClick={() => {
                  setShowModal(false);
                  setSelectedEmployee(null);
                  setNewEmployee({
                    primer_nombre: '',
                    apellido: '',
                    email: '',
                    numero_telefono: '',
                    fecha_contratacion: '',
                    id_trabajo: '',
                    salario: '',
                    porcentaje_comision: '',
                    id_departamento: '',
                    id_gerente: ''
                  });
                }}
              >
                Cancelar
              </button>
              <button 
                className="save-btn" 
                onClick={() => {
                  console.log('🔍 Estado del formulario:', {
                    primer_nombre: newEmployee.primer_nombre,
                    apellido: newEmployee.apellido,
                    email: newEmployee.email,
                    fecha_contratacion: newEmployee.fecha_contratacion,
                    id_trabajo: newEmployee.id_trabajo,
                    salario: newEmployee.salario,
                    id_departamento: newEmployee.id_departamento,
                    id_gerente: newEmployee.id_gerente
                  });
                  handleSaveEmployee();
                }}
                disabled={!isFormValid()}
              >
                {selectedEmployee ? 'Actualizar Empleado' : 'Agregar Empleado'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Modal de detalles del empleado */}
      {showDetailModal && selectedEmployee && (
        <div className="modal-overlay" onClick={() => setShowDetailModal(false)}>
          <div className="modal-content detail-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Detalles del Empleado</h3>
              <button className="close-btn" onClick={() => setShowDetailModal(false)}>×</button>
            </div>
            
            <div className="modal-body">
              {(() => {
                const details = getEmployeeDetails(selectedEmployee);
                return (
                  <div className="employee-details">
                    {/* Información Personal */}
                    <div className="detail-section">
                      <h4>Información Personal</h4>
                      <div className="detail-grid">
                        <div className="detail-item">
                          <span className="detail-label">ID Empleado:</span>
                          <span className="detail-value">{details.id_empleado}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Nombre Completo:</span>
                          <span className="detail-value">{details.primer_nombre} {details.apellido}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Email:</span>
                          <span className="detail-value">{details.email}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Teléfono:</span>
                          <span className="detail-value">{details.numero_telefono || 'No especificado'}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Fecha de Contratación:</span>
                          <span className="detail-value">{new Date(details.fecha_contratacion).toLocaleDateString()}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Años en la Empresa:</span>
                          <span className="detail-value">{details.yearsWorking} años</span>
                        </div>
                      </div>
                    </div>

                    {/* Información Laboral */}
                    <div className="detail-section">
                      <h4>Información Laboral</h4>
                      <div className="detail-grid">
                        <div className="detail-item">
                          <span className="detail-label">Puesto de Trabajo:</span>
                          <span className="detail-value">{details.titulo_trabajo}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Código de Trabajo:</span>
                          <span className="detail-value">{details.id_trabajo}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Departamento:</span>
                          <span className="detail-value">{details.nombre_departamento}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">ID Departamento:</span>
                          <span className="detail-value">{details.id_departamento}</span>
                        </div>
                        {details.job && (
                          <>
                            <div className="detail-item">
                              <span className="detail-label">Rango Salarial del Puesto:</span>
                              <span className="detail-value">
                                ${details.job.salario_minimo?.toLocaleString()} - ${details.job.salario_maximo?.toLocaleString()}
                              </span>
                            </div>
                          </>
                        )}
                      </div>
                    </div>

                    {/* Información de Compensación */}
                    <div className="detail-section">
                      <h4>Compensación</h4>
                      <div className="detail-grid">
                        <div className="detail-item">
                          <span className="detail-label">Salario Base:</span>
                          <span className="detail-value salary-highlight">${details.salario?.toLocaleString()}</span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Porcentaje de Comisión:</span>
                          <span className="detail-value">
                            {details.porcentaje_comision ? `${(details.porcentaje_comision * 100).toFixed(1)}%` : 'No aplica'}
                          </span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Comisión Estimada:</span>
                          <span className="detail-value">
                            {details.porcentaje_comision ? `$${(details.salario * details.porcentaje_comision).toLocaleString()}` : 'No aplica'}
                          </span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Compensación Total:</span>
                          <span className="detail-value total-compensation">${details.totalCompensation?.toLocaleString()}</span>
                        </div>
                      </div>
                    </div>

                    {/* Jerarquía Organizacional */}
                    <div className="detail-section">
                      <h4>Jerarquía Organizacional</h4>
                      <div className="detail-grid">
                        <div className="detail-item">
                          <span className="detail-label">Gerente Directo:</span>
                          <span className="detail-value">
                            {details.manager ? 
                              `${details.manager.primer_nombre} ${details.manager.apellido} (ID: ${details.manager.id_empleado})` : 
                              'Sin gerente asignado'
                            }
                          </span>
                        </div>
                        <div className="detail-item">
                          <span className="detail-label">Subordinados Directos:</span>
                          <span className="detail-value">{details.subordinates.length} empleado(s)</span>
                        </div>
                      </div>
                      
                      {details.subordinates.length > 0 && (
                        <div className="subordinates-list">
                          <h5>Empleados a su cargo:</h5>
                          <div className="subordinates-grid">
                            {details.subordinates.map(sub => (
                              <div key={sub.id_empleado} className="subordinate-item">
                                <span className="subordinate-name">{sub.primer_nombre} {sub.apellido}</span>
                                <span className="subordinate-job">{sub.titulo_trabajo}</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Estadísticas y Métricas */}
                    <div className="detail-section">
                      <h4>Estadísticas</h4>
                      <div className="stats-grid">
                        <div className="stat-card-detail">
                          <span className="stat-number">{details.yearsWorking}</span>
                          <span className="stat-label">Años de Experiencia</span>
                        </div>
                        <div className="stat-card-detail">
                          <span className="stat-number">{details.subordinates.length}</span>
                          <span className="stat-label">Empleados a Cargo</span>
                        </div>
                        <div className="stat-card-detail">
                          <span className="stat-number">
                            {details.job ? `${Math.round((details.salario / details.job.salario_maximo) * 100)}%` : 'N/A'}
                          </span>
                          <span className="stat-label">Del Máximo Salarial</span>
                        </div>
                        <div className="stat-card-detail">
                          <span className="stat-number">
                            {details.porcentaje_comision ? 'Sí' : 'No'}
                          </span>
                          <span className="stat-label">Comisión Variable</span>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })()}
            </div>
            
            <div className="modal-footer">
              <button 
                className="edit-btn-modal" 
                onClick={() => {
                  setShowDetailModal(false);
                  handleEditEmployee(selectedEmployee);
                }}
              >
                ✏️ Editar Empleado
              </button>
              <button 
                className="close-btn-modal" 
                onClick={() => setShowDetailModal(false)}
              >
                Cerrar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EmployeeManagement;
