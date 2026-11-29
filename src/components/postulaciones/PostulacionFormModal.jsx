import { Button } from '../ui/button'
import { Modal } from '../crud/CrudShell'
import { formatPeriodoLabel, formatStudentLabel } from '../../pages/postulantes/postulacionFormatters'

export default function PostulacionFormModal({
  editing = false, isStudent = false, loadingOptions = false, form, catalogs, activePeriods = [], eligibleStudents = [],
  visibleStudents = [], studentQuery = '', onStudentQuery = () => {}, onChange, onSave, onClose, noValidate = false,
  saving = false, error = '', fieldErrors = {}, labels = {},
}) {
  const capabilityFor = (item) => catalogs.capacidades?.[item.id]
  const fieldError = (value) => Array.isArray(value) ? value.join(' ') : value
  const Select = ({ label, name, items, format, disabled = () => false }) => (
    <label className="text-sm">
      {label}
      <select required value={form[name] || ''} onChange={(event) => onChange(name, event.target.value)} disabled={loadingOptions || (isStudent && saving)} className="mt-1 w-full rounded-lg border p-2 dark:bg-slate-950">
        <option value="">Seleccione</option>
        {items.map((item) => <option key={item.id} value={item.id} disabled={disabled(item)}>{format(item)}</option>)}
      </select>
      {fieldError(fieldErrors[name]) && <span role="alert" className="mt-1 block text-sm text-red-600">{fieldError(fieldErrors[name])}</span>}
    </label>
  )

  return <Modal title={editing ? 'Editar postulación' : 'Nueva postulación'} onClose={saving ? () => {} : onClose}>
    <form className="mt-4 grid gap-4 sm:grid-cols-2" onSubmit={onSave} noValidate={noValidate}>
      {isStudent && <p className="text-sm text-slate-600 sm:col-span-2">La postulación se registrará a tu nombre y abrirá el proceso correspondiente a la modalidad elegida.</p>}
      {editing ? <>
        <label className="text-sm">Código<input required value={form.codigo || ''} onChange={(event) => onChange('codigo', event.target.value)} className="mt-1 w-full rounded-lg border px-3 py-2 dark:bg-slate-950" />{fieldError(fieldErrors.codigo) && <span role="alert" className="mt-1 block text-sm text-red-600">{fieldError(fieldErrors.codigo)}</span>}</label>
        <div className="rounded-lg border bg-slate-50 p-4 sm:col-span-2 dark:border-slate-800 dark:bg-slate-950">
          <p className="text-sm font-semibold">Datos de solo lectura</p>
          <dl className="mt-3 grid gap-3 sm:grid-cols-2">
            <div><dt className="text-slate-500">Estudiante</dt><dd>{labels.student}</dd></div>
            <div><dt className="text-slate-500">Modalidad</dt><dd>{labels.modality}</dd></div>
            <div><dt className="text-slate-500">Gestión y semestre</dt><dd>{labels.period}</dd></div>
            <div><dt className="text-slate-500">Tipo de registro</dt><dd>{labels.type}</dd></div>
            <div><dt className="text-slate-500">Estado técnico</dt><dd>{labels.state}</dd></div>
          </dl>
          <p className="mt-3 text-xs text-slate-500">Estudiante, modalidad, periodo y estado no se modifican desde esta edición básica.</p>
        </div>
      </> : !isStudent && <div>
        <label className="text-sm" htmlFor="student-search">Buscar estudiante</label>
        <input id="student-search" value={studentQuery} onChange={(event) => onStudentQuery(event.target.value)} placeholder="Código, CI o nombre" className="mt-1 w-full rounded-lg border px-3 py-2 dark:bg-slate-950" />
        <label className="mt-2 block text-sm" htmlFor="student-select">Estudiante</label>
        <select id="student-select" required value={form.estudiante || ''} onChange={(event) => onChange('estudiante', event.target.value)} className="mt-1 w-full rounded-lg border p-2 dark:bg-slate-950">
          <option value="">Seleccione un estudiante</option>{visibleStudents.map((item) => <option key={item.id} value={item.id}>{formatStudentLabel(item)}</option>)}
        </select>
        {fieldError(fieldErrors.estudiante) && <p role="alert" className="mt-1 text-sm text-red-600">{fieldError(fieldErrors.estudiante)}</p>}
        {!eligibleStudents.length && <p className="mt-1 text-sm text-slate-500">No se encontraron estudiantes activos.</p>}
      </div>}
      {!editing && !isStudent && <label className="text-sm sm:col-span-2">Tipo de registro<select value={form.tipo_registro || 'SEGUIMIENTO'} onChange={(event) => onChange('tipo_registro', event.target.value)} className="mt-1 w-full rounded-lg border p-2 dark:bg-slate-950"><option value="SEGUIMIENTO">Proceso con seguimiento</option><option value="HISTORICO">Registro histórico</option></select></label>}
      {!editing && <Select label="Modalidad" name="modalidad" items={catalogs.modalidades || catalogs.modalities || []} format={(item) => {
        const capability = capabilityFor(item)
        return capability?.soportada && capability?.configuracion_valida ? item.nombre : `${item.nombre} — Próximamente / No configurada`
      }} disabled={(item) => { const capability = capabilityFor(item); return !capability?.soportada || !capability?.configuracion_valida }} />}
      {!editing && <Select label="Gestión / Semestre" name="periodo" items={activePeriods.length ? activePeriods : catalogs.periodos || catalogs.periods || []} format={formatPeriodoLabel} />}
      {!editing && loadingOptions && <p role="status" className="text-sm text-slate-500 sm:col-span-2">Cargando opciones…</p>}
      {!editing && !loadingOptions && !(activePeriods.length || (catalogs.periodos || catalogs.periods || []).length) && <p role="status" className="text-sm text-amber-700 sm:col-span-2">No existen periodos académicos activos.</p>}
      <label className="text-sm sm:col-span-2">Observaciones<textarea value={form.observaciones_generales || ''} onChange={(event) => onChange('observaciones_generales', event.target.value)} className="mt-1 w-full rounded-lg border p-3 dark:bg-slate-950" /></label>
      {error && <p role="alert" className="text-red-600 sm:col-span-2">{error}</p>}
      <div className="flex flex-wrap justify-end gap-2 sm:col-span-2">
        <Button type="button" variant="outline" disabled={saving} onClick={onClose}>Cancelar</Button>
        <Button disabled={saving || loadingOptions || (!editing && !(activePeriods.length || (catalogs.periodos || catalogs.periods || []).length))}>{saving ? 'Guardando…' : 'Guardar'}</Button>
      </div>
    </form>
  </Modal>
}
